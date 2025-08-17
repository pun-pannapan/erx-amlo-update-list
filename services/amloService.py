import base64
import requests
import contextlib
import OpenSSL.crypto
import tempfile
import gnupg
import zipfile
import io
import pandas as pd
from io import BytesIO
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)
pd.options.mode.chained_assignment = None  # default='warn'

from config import (
    AMLO_SIGNATURE_USER,
    AMLO_SIGNATURE_PASS,
    AMLO_SIGNATURE_X_API_KEY,
    AMLO_PFX_PATH,
    AMLO_PFX_PASSPHRASE,
    AMLO_SIGNATURE_PASSPHRASE,
    AMLO_PRIVATE_KEY,
    # AMLO_PFX_BYTES
    #,PFX_CERTIFICATE
)

from amloUrls import (
    urls
)
# Configs
username = AMLO_SIGNATURE_USER
password = AMLO_SIGNATURE_PASS
x_api_key = AMLO_SIGNATURE_X_API_KEY
pfx_path = AMLO_PFX_PATH
pfx_passphrase = AMLO_PFX_PASSPHRASE
decrypt_passphrase = AMLO_SIGNATURE_PASSPHRASE
decrypt_key = AMLO_PRIVATE_KEY
# pfx_bytes = bytes(AMLO_PFX_BYTES, 'utf-8')
# Import decryption key
gpg = gnupg.GPG()
key_data = open(decrypt_key).read()
# key_data = decrypt_key
import_result = gpg.import_keys(key_data)

# Create 18 empty dataframes
global_df_address = pd.DataFrame()
global_df_birthinfo = pd.DataFrame()
global_df_classification = pd.DataFrame()
global_df_criminal = pd.DataFrame()
global_df_description = pd.DataFrame()
global_df_education = pd.DataFrame()
global_df_falsepositive = pd.DataFrame()
global_df_idnumber = pd.DataFrame()
global_df_image = pd.DataFrame()
global_df_master = pd.DataFrame()
global_df_name = pd.DataFrame()
global_df_relationship = pd.DataFrame()
global_df_resident = pd.DataFrame()
global_df_role = pd.DataFrame()
global_df_sanction = pd.DataFrame()
global_df_source = pd.DataFrame()
global_df_str = pd.DataFrame()
global_df_vessel = pd.DataFrame()

def reset_data():
    global global_df_address, global_df_birthinfo, global_df_classification, global_df_criminal, global_df_description, global_df_education, global_df_falsepositive, global_df_idnumber, global_df_image, global_df_master, global_df_name, global_df_relationship, global_df_resident, global_df_role, global_df_sanction, global_df_source, global_df_str, global_df_vessel

    global_df_address = pd.DataFrame()
    global_df_birthinfo = pd.DataFrame()
    global_df_classification = pd.DataFrame()
    global_df_criminal = pd.DataFrame()
    global_df_description = pd.DataFrame()
    global_df_education = pd.DataFrame()
    global_df_falsepositive = pd.DataFrame()
    global_df_idnumber = pd.DataFrame()
    global_df_image = pd.DataFrame()
    global_df_master = pd.DataFrame()
    global_df_name = pd.DataFrame()
    global_df_relationship = pd.DataFrame()
    global_df_resident = pd.DataFrame()
    global_df_role = pd.DataFrame()
    global_df_sanction = pd.DataFrame()
    global_df_source = pd.DataFrame()
    global_df_str = pd.DataFrame()
    global_df_vessel = pd.DataFrame()

# Decrypts the .pfx file to be used with requests
@contextlib.contextmanager
def pfx_to_pem(pfx_path, pfx_password):
#def pfx_to_pem(pfx_password):
    with tempfile.NamedTemporaryFile(suffix='.pem') as t_pem:
        t_pem.close()
        f_pem = open(t_pem.name, 'wb')
        pfx = open(pfx_path, 'rb').read()
        p12 = OpenSSL.crypto.load_pkcs12(pfx, bytes(pfx_password,'utf-8'))
        f_pem.write(OpenSSL.crypto.dump_privatekey(OpenSSL.crypto.FILETYPE_PEM, p12.get_privatekey()))
        f_pem.write(OpenSSL.crypto.dump_certificate(OpenSSL.crypto.FILETYPE_PEM, p12.get_certificate()))
        ca = p12.get_ca_certificates()
        if ca is not None:
            for cert in ca:
                f_pem.write(OpenSSL.crypto.dump_certificate(OpenSSL.crypto.FILETYPE_PEM, cert))
        f_pem.close()
        yield t_pem.name

def append_data_from_single_url(url):
    global global_df_address, global_df_birthinfo, global_df_classification, global_df_criminal, global_df_description, global_df_education, global_df_falsepositive, global_df_idnumber, global_df_image, global_df_master, global_df_name, global_df_relationship, global_df_resident, global_df_role, global_df_sanction, global_df_source, global_df_str, global_df_vessel
    # Create Authentication and request api
    userpass = username + ':' + password
    encoded_u = base64.b64encode(userpass.encode()).decode()
    headers = {"Authorization": "Basic %s" % encoded_u, "x-api-key": x_api_key}
    try:
        print('fetching: ', url)
        result = requests.post(url, cert=cert, headers=headers, timeout=30)
        # Decrypt data
        if result.status_code == 200:
            result = result.json()
            decoded_result = base64.b64decode(result["Result"])
            decrypted_result = gpg.decrypt(decoded_result, passphrase=decrypt_passphrase)
            zipfiles = zipfile.ZipFile(io.BytesIO(decrypted_result.data))
            # Convert Zipfiles to dataframes
            for file in zipfiles.infolist():
                file_name = file.filename.split('-')[-1]
                bytes_data = zipfiles.open(name = file.filename, mode = 'r').read()
                data = pd.read_csv(BytesIO(bytes_data))
                # Append to 18 global dataframes
                if file_name == 'address.csv':
                    global_df_address = pd.concat([global_df_address, data],ignore_index = True)
                elif file_name == 'birthinfo.csv':
                    global_df_birthinfo = pd.concat([global_df_birthinfo, data],ignore_index = True)
                elif file_name == 'classification.csv':
                    global_df_classification = pd.concat([global_df_classification, data],ignore_index = True)
                elif file_name == 'criminal.csv':
                    global_df_criminal = pd.concat([global_df_criminal, data],ignore_index = True)
                elif file_name == 'description.csv':
                    global_df_description = pd.concat([global_df_description, data],ignore_index = True)
                elif file_name == 'education.csv':
                    global_df_education = pd.concat([global_df_education, data],ignore_index = True)
                elif file_name == 'falsepositive.csv':
                    global_df_falsepositive = pd.concat([global_df_falsepositive, data],ignore_index = True)
                elif file_name == 'idnumber.csv':
                    global_df_idnumber = pd.concat([global_df_idnumber, data],ignore_index = True)
                elif file_name == 'image.csv':
                    global_df_image = pd.concat([global_df_image, data],ignore_index = True)
                elif file_name == 'master.csv':
                    global_df_master = pd.concat([global_df_master, data],ignore_index = True)
                elif file_name == 'name.csv':
                    global_df_name = pd.concat([global_df_name, data],ignore_index = True)
                elif file_name == 'relationship.csv':
                    global_df_relationship = pd.concat([global_df_relationship, data],ignore_index = True)
                elif file_name == 'resident.csv':
                    global_df_resident = pd.concat([global_df_resident, data],ignore_index = True)
                elif file_name == 'role.csv':
                    global_df_role = pd.concat([global_df_role, data],ignore_index = True)
                elif file_name == 'sanction.csv':
                    global_df_sanction = pd.concat([global_df_sanction, data],ignore_index = True)
                elif file_name == 'source.csv':
                    global_df_source = pd.concat([global_df_source, data],ignore_index = True)
                elif file_name == 'str.csv':
                    global_df_str = pd.concat([global_df_str, data],ignore_index = True)
                elif file_name == 'vessel.csv':
                    global_df_vessel = pd.concat([global_df_vessel, data],ignore_index = True)
            zipfiles.close()
        return 'Success'
    except requests.exceptions.Timeout:
        return 'Amlo Timed out'

def append_data_from_multiple_urls():
    global cert
    with pfx_to_pem(pfx_path, pfx_passphrase) as cert:
    # with pfx_to_pem(pfx_passphrase) as cert:
        for url in urls:
            result = append_data_from_single_url(url)
            print(result)
            if result == 'Amlo Timed out':
                break
    return result

def create_amlo_df():
    global global_df_address, global_df_birthinfo, global_df_classification, global_df_criminal, global_df_description, global_df_education, global_df_falsepositive, global_df_idnumber, global_df_image, global_df_master, global_df_name, global_df_relationship, global_df_resident, global_df_role, global_df_sanction, global_df_source, global_df_str, global_df_vessel
    result_df = pd.DataFrame()
    # merging master, name, and address df
    result_df = concat_master_df(result_df, global_df_master)
    result_df = merge_name_df(result_df, global_df_name)
    result_df = merge_address_df(result_df, global_df_address)
    result_df = merge_description_df(result_df, global_df_source=global_df_description)
    result_df = merge_id_df(result_df, global_df_idnumber)
    if result_df.shape[0]:
       result_df = addPartitionKey(result_df)
       result_df = result_df[['id','fullName','partitionKey','entityType','groupName','status','uid','batchNo','batchDate','titleTh','firstNameTh','lastNameTh','middleName','originalName','gender','personalId','passportNo','passportNo2','passportNo3','passportNo4','passportNo5','birthday','birthPlace','address','district','province','country']].fillna('')
    return result_df

def concat_master_df(result_df, global_df_master):
    if global_df_master.shape[0] != 0:
        data = global_df_master[['INFO_SOURCE','ENTITY_ID','ENTITY_TYPE','ACTIVE_STATUS','DATE_OF_BIRTH','BIRTH_PLACE','GENDER','BATCH_NO', 'BATCH_DATE']]
        data.columns = ['groupName','id','entityType','status','birthday', 'birthPlace','gender','batchNo','batchDate']
        # Convert DATE_OF_BIRTH to YYYY-MM-DD format
        data = convert_dob(data)
        result_df = data
    return result_df

def merge_name_df(result_df, global_df_name):
    if global_df_name.shape[0] != 0:
        data = global_df_name[['ENTITY_ID','SINGLE_STRING_NAME','FIRST_NAME','SURNAME','MIDDLE_NAME','ORIGINAL_SCRIPT_NAME','SUFFIX']].fillna('')
        data.columns = ['id','fullName','firstNameTh','lastNameTh','middleName','originalName','titleTh']
        # Create new column when an entity has more than one name
        data = unstack_values(data, [{"column":"fullName", "count":2},{"column":"firstNameTh","count":1}, {"column":"lastNameTh","count":1}, {"column":"middleName","count":1}, {"column":"originalName","count":1}, {"column":"titleTh","count":1}])
        # shorten long string
        # data['NAME'] = shorten_long_string(data['NAME'],max_characters=145)
        # merge
        result_df = result_df.merge(data, how='left', on='id')
    return result_df

def merge_address_df(result_df, global_df_address):
    if global_df_address.shape[0] != 0:
        data = global_df_address[['ENTITY_ID','ADDRESS_LINE','ADDRESS_CITY','ADDRESS_STATE','ADDRESS_COUNTRY']].fillna('')
        data.columns = ['id','address','district','province','country']
        # Create new column when an entity has more than one address
        data = unstack_values(data,[{"column":"address","count":2},{"column":"district","count":2},{"column":"province","count":2},{"column":"country","count":2}])
        # merge
        result_df = result_df.merge(data, how='left', on='id')
    return result_df

def merge_description_df(result_df, global_df_source):
    if global_df_source.shape[0] != 0:
        data = global_df_source[['ENTITY_ID','DESCRIPTION']].fillna('')
        data.columns = ['id','uid']
        result_df = result_df.merge(data, how='left', on='id')
    else:
        result_df['uid'] = None
    return result_df

def merge_id_df(result_df, global_df_idnumber):
    if global_df_idnumber.shape[0] != 0:
        data = global_df_idnumber[['ENTITY_ID','ID_TYPE','ID_VALUE']].fillna('')
        data.columns = ['id','ID_TYPE','ID_VALUE']
        data = unstack_rows(data,'ID_TYPE','ID_VALUE',[{"column":"personalId","count":1,"value":"National ID"},{"column":"passportNo","count":5,"value":"Passport"}])
        result_df = result_df.merge(data, how='left', on='id')
    return result_df

# Convert DATE_OF_BIRTH to YYYY-MM-DD format
def convert_dob(data):
    data['birthday'] = data['birthday'].fillna('')
    for i in range(0,data.shape[0]):
        try:
            date = pd.to_datetime(data['birthday'][i], format = "%d/%m/%Y").strftime('%Y-%m-%d')
        except Exception as e:
            try:
                date = pd.to_datetime(data['birthday'][i]).strftime('%Y-%m-%d')
            except Exception as e:
                date = ''
        data['birthday'][i] = str(date)
    return data

partionKeyMapping = {
    "FREEZE-05":"THAILAND",
    "FREEZE-04-UN1267":"UN",
    "FREEZE-04-UN1988":"UN",
    "FREEZE-15-UN1718":"UN",
    "FREEZE-04-UN2231":"UN",
    "HR-02":"HR02",
    "HR-08-RISK":"HR08"
}


def addPartitionKey(data):
    data['groupName'] = data['groupName'].fillna('')
    data['partitionKey'] = data["groupName"].map(partionKeyMapping)
    return data

# Filter rows with incorrect DOB format
def filter_DOB_amlo_df(data):
    data = data[pd.to_datetime(data['birthday'], errors='coerce',format='%Y-%m-%d').notnull()]
    data = data.reset_index(drop=True)
    return data

# Function for combining data when an entity has more than one values for each variable
def unstack_values(data, columns_desc):
    entity_id_list = list(set(data['id']))
    result = pd.DataFrame()
    for entity_id in entity_id_list:
        entity_data = data[data['id']==entity_id]
        entity_data = entity_data.reset_index(drop=True)
        new_data = {'id': entity_data['id'][0]}
        for column_desc in columns_desc:
            column = column_desc["column"]
            count = column_desc["count"]
            new_data[column] = str(entity_data[column][0]) if entity_data.shape[0] > 0 else None
            for i in range(1,count):
                new_data[f"{column}{i+1}"] = str(entity_data[column][i]) if entity_data.shape[0] > i else None
        result = pd.concat([result, pd.DataFrame([new_data])],ignore_index = True)
    result = result.reset_index(drop=True)
    return result

# Function for combining data when an entity has more than one values for each variable
def unstack_rows(data, columnType, columnValue, columns_desc):
    entity_id_list = list(set(data['id']))
    result = pd.DataFrame()
    for entity_id in entity_id_list:
        new_data = {'id': entity_id}
        for column_desc in columns_desc:
            column = column_desc["column"]
            count = column_desc["count"]
            value = column_desc["value"]
            entity_data = data[(data['id']==entity_id) & (data[columnType]==value)]
            entity_data = entity_data.reset_index(drop=True)
            new_data[column] = str(entity_data[columnValue][0]) if entity_data.shape[0] > 0 else None
            for i in range(1,count):
                new_data[f"{column}{i+1}"] = str(entity_data[columnValue][i]) if entity_data.shape[0] > i else None
        result = pd.concat([result, pd.DataFrame([new_data])],ignore_index = True)
    result = result.reset_index(drop=True)
    return result

# Function for shorting long string
def shorten_long_string(data,max_characters):
    data = data.fillna('')
    data = data.str[:max_characters]
    return data
