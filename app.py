from flask import Flask, render_template, request, jsonify
from webauthn import (
    generate_registration_options,
    verify_registration_response,
    generate_authentication_options,
    verify_authentication_response,
    options_to_json
)
from webauthn.helpers import options_to_json_dict
from webauthn.helpers.structs import (
    PublicKeyCredentialDescriptor,
    UserVerificationRequirement,
    AuthenticatorSelectionCriteria,
    AuthenticatorAttachment,
    AttestationConveyancePreference
)
from webauthn.helpers.cose import COSEAlgorithmIdentifier
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(32)

# Almacenamiento en memoria
users_db = {}  # {username: {id, credentials: []}}
challenges = {}  # {username: challenge}

RP_ID = "localhost"
RP_NAME = "YubiKey Demo"
ORIGIN = "http://localhost:5000"

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/register/options', methods=['POST'])
def register_options():
    data = request.json
    username = data['username']
    
    print(f"\n{'='*50}")
    print(f"📝 REGISTRO - Generando opciones para: {username}")
    print(f"{'='*50}")
    
    user_id = secrets.token_bytes(32)
    
    options = generate_registration_options(
        rp_id=RP_ID,
        rp_name=RP_NAME,
        user_id=user_id,
        user_name=username,
        user_display_name=username,
        attestation=AttestationConveyancePreference.NONE,
        authenticator_selection=AuthenticatorSelectionCriteria(
            authenticator_attachment=AuthenticatorAttachment.CROSS_PLATFORM,
            user_verification=UserVerificationRequirement.DISCOURAGED
        ),
        supported_pub_key_algs=[
            COSEAlgorithmIdentifier.ECDSA_SHA_256,
            COSEAlgorithmIdentifier.RSASSA_PKCS1_v1_5_SHA_256
        ]
    )
    
    # Guardar challenge y user_id
    challenges[username] = {
        'challenge': options.challenge,
        'user_id': user_id
    }
    
    print(f"✅ Challenge generado: {options.challenge.hex()[:32]}...")
    print(f"✅ User ID: {user_id.hex()[:32]}...")
    
    return jsonify(options_to_json_dict(options))

@app.route('/register/verify', methods=['POST'])
def register_verify():
    data = request.json
    username = data['username']
    credential = data['credential']
    
    print(f"\n{'='*50}")
    print(f"🔍 VERIFICANDO REGISTRO para: {username}")
    print(f"{'='*50}")
    
    if username not in challenges:
        print("❌ No se encontró challenge para este usuario")
        return jsonify({'success': False, 'error': 'Challenge no encontrado'})
    
    try:
        challenge_data = challenges[username]
        
        verification = verify_registration_response(
            credential=credential,
            expected_challenge=challenge_data['challenge'],
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID
        )
        
        # Guardar usuario y credencial
        users_db[username] = {
            'id': challenge_data['user_id'],
            'credentials': [{
                'id': credential['rawId'],
                'public_key': verification.credential_public_key,
                'sign_count': verification.sign_count,
                'credential_id': verification.credential_id
            }]
        }
        
        print(f"✅ Registro verificado exitosamente")
        print(f"✅ Credencial ID: {verification.credential_id.hex()[:32]}...")
        print(f"✅ Sign count: {verification.sign_count}")
        print(f"📊 Total usuarios registrados: {len(users_db)}")
        
        del challenges[username]
        
        return jsonify({
            'success': True, 
            'message': f'Usuario {username} registrado exitosamente con YubiKey'
        })
        
    except Exception as e:
        print(f"❌ Error en verificación: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

@app.route('/login/options', methods=['POST'])
def login_options():
    data = request.json
    username = data['username']
    
    print(f"\n{'='*50}")
    print(f"🔐 LOGIN - Generando opciones para: {username}")
    print(f"{'='*50}")
    
    if username not in users_db:
        print(f"❌ Usuario {username} no encontrado")
        return jsonify({'success': False, 'error': 'Usuario no registrado'}), 404
    
    user = users_db[username]
    
    allow_credentials = [
        PublicKeyCredentialDescriptor(id=cred['credential_id'])
        for cred in user['credentials']
    ]
    
    options = generate_authentication_options(
        rp_id=RP_ID,
        allow_credentials=allow_credentials,
        user_verification=UserVerificationRequirement.DISCOURAGED
    )
    
    challenges[username] = options.challenge
    
    print(f"✅ Challenge generado: {options.challenge.hex()[:32]}...")
    print(f"✅ Credenciales permitidas: {len(allow_credentials)}")
    
    return jsonify(options_to_json_dict(options))

@app.route('/login/verify', methods=['POST'])
def login_verify():
    data = request.json
    username = data['username']
    credential = data['credential']
    
    print(f"\n{'='*50}")
    print(f"🔍 VERIFICANDO LOGIN para: {username}")
    print(f"{'='*50}")
    
    if username not in users_db or username not in challenges:
        print("❌ Usuario o challenge no encontrado")
        return jsonify({'success': False, 'error': 'Error de autenticación'})
    
    try:
        user = users_db[username]
        user_credential = user['credentials'][0]
        
        verification = verify_authentication_response(
            credential=credential,
            expected_challenge=challenges[username],
            expected_origin=ORIGIN,
            expected_rp_id=RP_ID,
            credential_public_key=user_credential['public_key'],
            credential_current_sign_count=user_credential['sign_count']
        )
        
        # Actualizar sign count
        user_credential['sign_count'] = verification.new_sign_count
        
        print(f"✅ Login verificado exitosamente")
        print(f"✅ Nuevo sign count: {verification.new_sign_count}")
        
        del challenges[username]
        
        return jsonify({
            'success': True,
            'message': f'Login exitoso para {username}'
        })
        
    except Exception as e:
        print(f"❌ Error en verificación: {str(e)}")
        return jsonify({'success': False, 'error': str(e)})

if __name__ == '__main__':
    print("\n" + "="*50)
    print("🚀 YubiKey WebAuthn Demo Server")
    print("="*50)
    print("📍 URL: http://localhost:5000")
    print("🔑 Asegúrate de tener tu YubiKey conectada")
    print("="*50 + "\n")
    
    app.run(debug=True, port=5000)