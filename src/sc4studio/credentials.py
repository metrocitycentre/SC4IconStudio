"""Windows Credential Manager generic credentials. No plaintext fallback."""
import ctypes,sys
TARGET='MetroCityCentre/SC4IconStudio/OnlineAI'
_SESSION={}

class Credentials:
    def __init__(self,provider='pollinations',endpoint=''):
        import hashlib
        self.session=''
        suffix=provider if provider=='pollinations' else 'custom-'+hashlib.sha256(endpoint.encode()).hexdigest()[:24]
        self.target=TARGET+'/'+suffix
    def _api(self):
        from ctypes import wintypes as w
        class Credential(ctypes.Structure):
            _fields_=[('Flags',w.DWORD),('Type',w.DWORD),('TargetName',w.LPWSTR),
                ('Comment',w.LPWSTR),('LastWritten',w.FILETIME),('CredentialBlobSize',w.DWORD),
                ('CredentialBlob',ctypes.POINTER(ctypes.c_ubyte)),('Persist',w.DWORD),
                ('AttributeCount',w.DWORD),('Attributes',ctypes.c_void_p),
                ('TargetAlias',w.LPWSTR),('UserName',w.LPWSTR)]
        api=ctypes.WinDLL('advapi32',use_last_error=True)
        api.CredWriteW.argtypes=[ctypes.POINTER(Credential),w.DWORD]
        api.CredReadW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD,ctypes.POINTER(ctypes.POINTER(Credential))]
        api.CredDeleteW.argtypes=[w.LPCWSTR,w.DWORD,w.DWORD]
        api.CredFree.argtypes=[ctypes.c_void_p]
        return api,Credential
    def read(self):
        if sys.platform!='win32':return _SESSION.get(self.target,'')
        api,C=self._api();ptr=ctypes.POINTER(C)()
        if not api.CredReadW(self.target,1,0,ctypes.byref(ptr)):
            if ctypes.get_last_error()==1168:return ''
            raise OSError('Windows Credential Manager could not read the key.')
        try:return ctypes.string_at(ptr.contents.CredentialBlob,ptr.contents.CredentialBlobSize).decode('utf-8')
        finally:api.CredFree(ptr)
    def save(self,key):
        if len(key.encode())>2560:raise ValueError('Credential is too long.')
        if sys.platform!='win32':
            _SESSION[self.target]=key;return
        api,C=self._api()
        if not key:
            if not api.CredDeleteW(self.target,1,0) and ctypes.get_last_error()!=1168:
                raise OSError('Windows Credential Manager could not delete the key.')
            return
        raw=key.encode('utf-8');buf=(ctypes.c_ubyte*len(raw)).from_buffer_copy(raw)
        cred=C();cred.Type=1;cred.TargetName=self.target;cred.UserName='SC4 Icon Studio'
        cred.CredentialBlobSize=len(raw);cred.CredentialBlob=buf;cred.Persist=2
        if not api.CredWriteW(ctypes.byref(cred),0):raise OSError('Windows Credential Manager could not save the key.')
