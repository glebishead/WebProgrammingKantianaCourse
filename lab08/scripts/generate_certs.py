"""
Генерация self-signed SSL сертификатов для локальной разработки.
"""
from cryptography import x509
from cryptography.x509.oid import NameOID
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from datetime import datetime, timedelta
import os

def generate_certificates():
    """Генерирует self-signed сертификат и ключ"""
    
    # Генерируем приватный ключ
    key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    
    # Создаём сертификат
    subject = issuer = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, "RU"),
        x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "Kaliningrad"),
        x509.NameAttribute(NameOID.LOCALITY_NAME, "Kaliningrad"),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, "BFU Kant"),
        x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
    ])
    
    cert = x509.CertificateBuilder().subject_name(
        subject
    ).issuer_name(
        issuer
    ).public_key(
        key.public_key()
    ).serial_number(
        x509.random_serial_number()
    ).not_valid_before(
        datetime.utcnow()
    ).not_valid_after(
        datetime.utcnow() + timedelta(days=365)
    ).add_extension(
        x509.SubjectAlternativeName([
            x509.DNSName("localhost"),
            x509.DNSName("127.0.0.1"),
        ]),
        critical=False,
    ).sign(key, hashes.SHA256())
    
    # Сохраняем ключ
    key_path = os.path.join(os.path.dirname(__file__), "..", "nginx", "ssl", "key.pem")
    with open(key_path, "wb") as f:
        f.write(key.private_bytes(
            encoding=serialization.Encoding.PEM,
            format=serialization.PrivateFormat.TraditionalOpenSSL,
            encryption_algorithm=serialization.NoEncryption()
        ))
    
    # Сохраняем сертификат
    cert_path = os.path.join(os.path.dirname(__file__), "..", "nginx", "ssl", "cert.pem")
    with open(cert_path, "wb") as f:
        f.write(cert.public_bytes(serialization.Encoding.PEM))
    
    print(f"Сертификат создан: {cert_path}")
    print(f"Ключ создан: {key_path}")
    print("Срок действия: 365 дней")

if __name__ == "__main__":
    generate_certificates()