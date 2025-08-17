import base64
import os
import re
import struct
import tempfile
from dotenv import load_dotenv
import json
from azure.identity import DefaultAzureCredential
from azure.keyvault.secrets import SecretClient
from azure.keyvault.certificates import CertificateClient, CertificateContentType, CertificatePolicy
import OpenSSL.crypto

# Load environment variables from .env file
env_file_path = ".env"
load_dotenv(dotenv_path=env_file_path)

# Access environment variables
NODE_ENV = os.getenv("NODE_ENV")
if NODE_ENV is None:
    raise EnvironmentError("NODE_ENV environment variable not found in .env file")
NODE_ENV = str(NODE_ENV)

IS_DEBUG = os.getenv("IS_DEBUG", "false")
if IS_DEBUG is None:
    raise EnvironmentError("IS_DEBUG environment variable not found in .env file")
IS_DEBUG = True if IS_DEBUG == "true" else False

AMLO_SIGNATURE_USER = os.getenv("AMLO_SIGNATURE_USER")
if AMLO_SIGNATURE_USER is None:
    raise EnvironmentError("AMLO_SIGNATURE_USER environment variable not found in .env file")
AMLO_SIGNATURE_USER = str(AMLO_SIGNATURE_USER)

AMLO_SIGNATURE_PASS = os.getenv("AMLO_SIGNATURE_PASS")
if AMLO_SIGNATURE_PASS is None:
    raise EnvironmentError("AMLO_SIGNATURE_PASS environment variable not found in .env file")
AMLO_SIGNATURE_PASS = str(AMLO_SIGNATURE_PASS)

AMLO_SIGNATURE_X_API_KEY = os.getenv("AMLO_SIGNATURE_X_API_KEY")
if AMLO_SIGNATURE_X_API_KEY is None:
    raise EnvironmentError("AMLO_SIGNATURE_X_API_KEY environment variable not found in .env file")
AMLO_SIGNATURE_X_API_KEY = str(AMLO_SIGNATURE_X_API_KEY)

AMLO_PFX_PATH = os.getenv("AMLO_PFX_PATH")
if AMLO_PFX_PATH is None:
    raise EnvironmentError("AMLO_PFX_PATH environment variable not found in .env file")
AMLO_PFX_PATH = str(AMLO_PFX_PATH)

AMLO_PFX_PASSPHRASE = os.getenv("AMLO_PFX_PASSPHRASE")
if AMLO_PFX_PASSPHRASE is None:
    raise EnvironmentError("AMLO_PFX_PASSPHRASE environment variable not found in .env file")
AMLO_PFX_PASSPHRASE = str(AMLO_PFX_PASSPHRASE)

AMLO_SIGNATURE_PASSPHRASE = os.getenv("AMLO_SIGNATURE_PASSPHRASE")
if AMLO_SIGNATURE_PASSPHRASE is None:
    raise EnvironmentError("AMLO_SIGNATURE_PASSPHRASE environment variable not found in .env file")
AMLO_SIGNATURE_PASSPHRASE = str(AMLO_SIGNATURE_PASSPHRASE)

AMLO_PRIVATE_KEY_PATH = os.getenv("AMLO_PRIVATE_KEY_PATH")
if AMLO_PRIVATE_KEY_PATH is None:
    raise EnvironmentError("AMLO_PRIVATE_KEY_PATH environment variable not found in .env file")
AMLO_PRIVATE_KEY = str(AMLO_PRIVATE_KEY_PATH)

AZURE_COSMOS_CONNECTION_STRING = os.getenv("AZURE_COSMOS_CONNECTION_STRING")
if AZURE_COSMOS_CONNECTION_STRING is None:
    raise EnvironmentError("AZURE_COSMOS_CONNECTION_STRING environment variable not found in .env file")
AZURE_COSMOS_CONNECTION_STRING = str(AZURE_COSMOS_CONNECTION_STRING)

AZURE_COSMOS_DB = os.getenv("AZURE_COSMOS_DB")
if AZURE_COSMOS_DB is None:
    raise EnvironmentError("AZURE_COSMOS_DB environment variable not found in .env file")
AZURE_COSMOS_DB = str(AZURE_COSMOS_DB)

AZURE_COSMOS_CONTAINER = os.getenv("AZURE_COSMOS_CONTAINER")
if AZURE_COSMOS_CONTAINER is None:
    raise EnvironmentError("AZURE_COSMOS_CONTAINER environment variable not found in .env file")
AZURE_COSMOS_CONTAINER = str(AZURE_COSMOS_CONTAINER)

# Load from Azure keyvault
# azure_credential = DefaultAzureCredential()
# if azure_credential is None:
#     raise EnvironmentError("azure_credential environment variable not found in .env file")

# AZURE_KEY_VAULT_URL = os.getenv("AZURE_KEY_VAULT_URL")
# if AZURE_KEY_VAULT_URL is None:
#     raise EnvironmentError("AZURE_KEY_VAULT_URL environment variable not found in .env file")
# else:
#     AZURE_KEY_VAULT_URL = str(AZURE_KEY_VAULT_URL)    
#     secrete_client = SecretClient(vault_url=AZURE_KEY_VAULT_URL, credential=azure_credential)    
#     amlo_signature_user = secrete_client.get_secret("Amlo--Username")
#     amlo_signature_pass = secrete_client.get_secret("Amlo--Password")
#     amlo_signature_passphrase = secrete_client.get_secret("Amlo--Passphrase")
#     amlo_signature_x_api_key = secrete_client.get_secret("Amlo--ApiKey")
#     amlo_private_key = secrete_client.get_secret("Amlo--RsaKey")
#     amlo_pfx_passphrase = secrete_client.get_secret("Amlo--PfxPassphrase")
#     amlo_pfx_bytes = secrete_client.get_secret("Amlo--PfxBytes")
    

# AMLO_SIGNATURE_USER = str(amlo_signature_user.value)
# AMLO_SIGNATURE_PASS = str(amlo_signature_pass.value)
# AMLO_SIGNATURE_PASSPHRASE = str(amlo_signature_passphrase.value)
# AMLO_SIGNATURE_X_API_KEY = str(amlo_signature_x_api_key.value)
# AMLO_PRIVATE_KEY = str(amlo_private_key.value)
# AMLO_PFX_PASSPHRASE = str(amlo_pfx_passphrase.value)
# AMLO_PFX_BYTES = amlo_pfx_bytes.value
# pfx certificate
# certificate_client = CertificateClient(vault_url=AZURE_KEY_VAULT_URL, credential=azure_credential)
# certificate = certificate_client.get_certificate("amlo-certificate")
# PFX_CERTIFICATE = certificate

# secrete_client = SecretClient(vault_url=AZURE_KEY_VAULT_URL, credential=azure_credential)   
# encrypt_cert = str(secrete_client.get_secret("amlo-certificate").value)
# chk = secrete_client.get_secret("amlo-certificate")
# cert_base64 = base64.b64decode(encrypt_cert)
# # p12 = OpenSSL.crypto.load_pkcs12(cert_base64, bytes(AMLO_PFX_PASSPHRASE,'utf-8'))

# pfx = open("./keys/AMLO_APS_CA.pfx", 'rb').read() 
# p12 = OpenSSL.crypto.load_pkcs12(pfx, bytes(AMLO_PFX_PASSPHRASE,'utf-8'))
