# 🔐 YubiKey WebAuthn Demo

Demostración simple y educativa de autenticación sin contraseñas usando **YubiKey** y el estándar **WebAuthn**.

## 📋 Descripción

Este proyecto es una implementación minimalista de WebAuthn que muestra cómo funciona la autenticación con llaves de seguridad física (YubiKey). Está diseñado para ser didáctico y fácil de entender, perfecto para presentaciones y aprendizaje.

### ✨ Características

- ✅ Registro de usuarios con YubiKey
- ✅ Autenticación sin contraseñas
- ✅ Logs detallados en consola para seguimiento del flujo
- ✅ Interfaz web simple e intuitiva
- ✅ Almacenamiento en memoria (sin necesidad de base de datos)
- ✅ Código limpio y comentado

## 🎯 ¿Qué es WebAuthn?

WebAuthn (Web Authentication) es un estándar web que permite autenticación sin contraseñas usando:

- **Llaves de seguridad física** (como YubiKey)
- **Biometría** (Face ID, Touch ID, Windows Hello)
- **Dispositivos móviles** como autenticadores

### Ventajas sobre contraseñas tradicionales

| Característica | Contraseñas | WebAuthn |
|---------------|-------------|----------|
| Resistente a phishing | ❌ | ✅ |
| No se puede robar | ❌ | ✅ |
| No se puede adivinar | ❌ | ✅ |
| No requiere recordar | ❌ | ✅ |
| Criptográficamente seguro | ❌ | ✅ |

## 🚀 Instalación

### Prerrequisitos

- Python 3.8 o superior
- YubiKey (Serie 5 o superior recomendada)
- Navegador moderno (Chrome, Firefox, Edge, Safari)

### Pasos

1. **Clonar el repositorio**
```bash
git clone https://github.com/albertGil21/yubikey-webauthn-demo.git
cd yubikey-webauthn-demo
```

2. **Crear entorno virtual**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Instalar dependencias**
```bash
pip install flask webauthn
```

4. **Crear estructura de carpetas**
```bash
mkdir templates
```

5. **Colocar los archivos**
- `app.py` en la raíz
- `index.html` en la carpeta `templates/`

6. **Ejecutar**
```bash
python app.py
```

7. **Abrir navegador**
```
http://localhost:5000
```

## 📖 Cómo usar

### 1️⃣ Registro

1. Ingresa un nombre de usuario
2. Haz clic en **"Registrar con YubiKey"**
3. Inserta tu YubiKey cuando el navegador lo solicite
4. Toca el botón dorado de la YubiKey
5. ¡Listo! Usuario registrado

### 2️⃣ Login

1. Ingresa el mismo nombre de usuario
2. Haz clic en **"Login con YubiKey"**
3. Toca nuevamente el botón de la YubiKey
4. ¡Autenticado!

## 🔍 Cómo funciona

### Flujo de Registro

```
┌─────────┐         ┌──────────┐         ┌─────────┐
│ Cliente │         │ Servidor │         │ YubiKey │
└────┬────┘         └────┬─────┘         └────┬────┘
     │                   │                     │
     │ 1. Solicitar      │                     │
     │    Registro       │                     │
     ├──────────────────>│                     │
     │                   │                     │
     │ 2. Challenge +    │                     │
     │    User ID        │                     │
     │<──────────────────┤                     │
     │                   │                     │
     │ 3. Generar        │                     │
     │    Credenciales   │                     │
     ├───────────────────────────────────────>│
     │                   │                     │
     │                   │  4. Crear par de   │
     │                   │     llaves         │
     │                   │     (pública +     │
     │                   │      privada)      │
     │                   │                     │
     │ 5. Llave pública  │                     │
     │    + Firma        │                     │
     │<───────────────────────────────────────┤
     │                   │                     │
     │ 6. Enviar         │                     │
     │    credencial     │                     │
     ├──────────────────>│                     │
     │                   │                     │
     │                   │ 7. Verificar firma │
     │                   │    Guardar llave   │
     │                   │    pública         │
     │                   │                     │
     │ 8. ✅ Registro    │                     │
     │    exitoso        │                     │
     │<──────────────────┤                     │
```

### Flujo de Login

```
┌─────────┐         ┌──────────┐         ┌─────────┐
│ Cliente │         │ Servidor │         │ YubiKey │
└────┬────┘         └────┬─────┘         └────┬────┘
     │                   │                     │
     │ 1. Solicitar      │                     │
     │    Login          │                     │
     ├──────────────────>│                     │
     │                   │                     │
     │ 2. Challenge +    │                     │
     │    Credenciales   │                     │
     │    permitidas     │                     │
     │<──────────────────┤                     │
     │                   │                     │
     │ 3. Solicitar      │                     │
     │    firma          │                     │
     ├───────────────────────────────────────>│
     │                   │                     │
     │                   │  4. Firmar con     │
     │                   │     llave privada  │
     │                   │                     │
     │ 5. Firma +        │                     │
     │    Datos auth     │                     │
     │<───────────────────────────────────────┤
     │                   │                     │
     │ 6. Enviar firma   │                     │
     ├──────────────────>│                     │
     │                   │                     │
     │                   │ 7. Verificar con   │
     │                   │    llave pública   │
     │                   │                     │
     │ 8. ✅ Login       │                     │
     │    exitoso        │                     │
     │<──────────────────┤                     │
```

## 🔐 Conceptos Clave

### Challenge

Número aleatorio único generado por el servidor para cada operación. Previene ataques de replay.

```python
challenge = secrets.token_bytes(32)  # 32 bytes aleatorios
```

### Par de Llaves Criptográficas

- **Llave Privada**: Permanece SIEMPRE en la YubiKey, nunca sale del dispositivo
- **Llave Pública**: Se envía al servidor y se almacena para verificaciones futuras

### Sign Count

Contador interno de la YubiKey que se incrementa con cada uso. Permite detectar intentos de clonación.

```
Uso 1: Sign Count = 1
Uso 2: Sign Count = 2
Uso 3: Sign Count = 3
...
```

Si el servidor recibe un sign count menor al esperado, significa que alguien está usando una copia.

## 📊 Logs Explicados

### Registro
```
==================================================
📝 REGISTRO - Generando opciones para: juanito
==================================================
✅ Challenge generado: 3b9ac510d8fd2fda...
✅ User ID: 626074750a66757875...
```
El servidor genera un challenge único y un ID para el usuario.

```
==================================================
🔍 VERIFICANDO REGISTRO para: juanito
==================================================
✅ Registro verificado exitosamente
✅ Credencial ID: e973f71886a4c757...
✅ Sign count: 2
📊 Total usuarios registrados: 1
```
La firma es verificada y las credenciales se almacenan.

### Login
```
==================================================
🔐 LOGIN - Generando opciones para: juanito
==================================================
✅ Challenge generado: 28be047a62e9e319...
✅ Credenciales permitidas: 1
```
El servidor genera un nuevo challenge y busca las credenciales del usuario.

```
==================================================
🔍 VERIFICANDO LOGIN para: juanito
==================================================
✅ Login verificado exitosamente
✅ Nuevo sign count: 3
```
La firma es válida y el contador se incrementó correctamente.

## 🛡️ Seguridad

### ✅ Protección contra Phishing

La YubiKey verifica el dominio (Relying Party ID). No funcionará en sitios de phishing.

```python
RP_ID = "localhost"  # En producción: "tuapp.com"
```

### ✅ Resistente a Ataques de Replay

Cada challenge es único y de un solo uso.

### ✅ Prevención de Clonación

El sign count detecta si alguien intenta clonar la YubiKey.

### ✅ Criptografía Robusta

Usa ECDSA-SHA256 o RSA, estándares de la industria.

## 🎓 Casos de Uso

- **Demostración educativa** de WebAuthn
- **Prototipo rápido** de autenticación sin contraseñas
- **Base** para implementaciones más complejas
- **Presentaciones** técnicas sobre seguridad

## ⚠️ Limitaciones (Solo para Demo)

- ❌ Almacenamiento en memoria (se pierde al reiniciar)
- ❌ Sin HTTPS (requerido en producción)
- ❌ Sin persistencia de sesiones
- ❌ Sin manejo de múltiples credenciales por usuario
- ❌ Sin recuperación de cuenta

## 🚀 Para Producción

Si quieres usar esto en producción, necesitas:

1. **HTTPS obligatorio** - WebAuthn no funciona sin TLS
2. **Base de datos real** (PostgreSQL, MongoDB, etc.)
3. **Manejo de sesiones** (Flask-Login, JWT, etc.)
4. **Múltiples credenciales** por usuario (backup)
5. **Rate limiting** para prevenir ataques
6. **Logging y monitoreo** apropiado
7. **Tests unitarios** y de integración

## 📚 Recursos Adicionales

- [Especificación WebAuthn W3C](https://www.w3.org/TR/webauthn-2/)
- [YubiKey Developer Portal](https://developers.yubico.com/)
- [WebAuthn Guide](https://webauthn.guide/)
- [py_webauthn Documentation](https://github.com/duo-labs/py_webauthn)

## 🤝 Contribuciones

Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama (`git checkout -b feature/mejora`)
3. Commit tus cambios (`git commit -am 'Agrega nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/mejora`)
5. Abre un Pull Request

## 📝 Licencia

MIT License - siéntete libre de usar este código para aprender y enseñar.

## 👤 Autor

Alberto Luis Gil Sixi
Creado para fines educativos y demostración de WebAuthn.

## ⭐ Agradecimientos

- [Yubico](https://www.yubico.com/) por crear YubiKey
- [W3C](https://www.w3.org/) por el estándar WebAuthn
- La comunidad open source

---
