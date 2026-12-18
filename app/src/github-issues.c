/* Explicit, one-shot GitHub submission. Tokens are never persisted or logged. */
static W sfAuth[512],sfEdited[24000],sfIssueUrl[256];
static H sfToken,sfTokenLabel,sfBrowser;
static volatile int sfSending;
static U sfHttpStatus;
static int sfResult;
static void wipe(void *ptr,UP n){volatile unsigned char *p=ptr;while(n--)*p++=0;}
static int jsonquoted(char *dst,int n,int cap,const W *value){
 static char utf[100000];const char hex[]="0123456789abcdef";
 if(!WideCharToMultiByte(65001,0,value,-1,utf,sizeof(utf),0,0))return -1;
 if(n+1>=cap)return -1;dst[n++]='"';
 for(int i=0;utf[i];i++){
  unsigned char c=(unsigned char)utf[i];
  if(n+6>=cap)return -1;
  if(c=='"'||c=='\\'){dst[n++]='\\';dst[n++]=c;}
  else if(c<32){dst[n++]='\\';dst[n++]='u';dst[n++]='0';dst[n++]='0';dst[n++]=hex[c>>4];dst[n++]=hex[c&15];}
  else dst[n++]=c;
 }
 dst[n++]='"';dst[n]=0;return n;
}
static U sfissueworker(void *unused){
 static char payload[600000],response[32768];W headers[800];H session=0,conn=0,req=0;
 sfResult=0;sfHttpStatus=0;sfIssueUrl[0]=0;
 int n=append(payload,0,sizeof(payload),"{\"title\":");
 n=jsonquoted(payload,n,sizeof(payload),sfIssueTitle);
 if(n<0)goto done;
 n=append(payload,n,sizeof(payload),",\"body\":");n=jsonquoted(payload,n,sizeof(payload),sfEdited);
 if(n<0)goto done;
 n=append(payload,n,sizeof(payload),"}");
 copy(headers,L"Authorization: Bearer ",COUNT(headers));cat(headers,sfAuth,COUNT(headers));
 cat(headers,L"\r\nAccept: application/vnd.github+json\r\nContent-Type: application/json\r\nX-GitHub-Api-Version: 2022-11-28\r\n",COUNT(headers));
 session=WinHttpOpen(L"SC4 Icon Studio/0.2.2",0,0,0,0);if(!session)goto done;
 WinHttpSetTimeouts(session,10000,10000,20000,20000);
 conn=WinHttpConnect(session,L"api.github.com",443,0);if(!conn)goto done;
 req=WinHttpOpenRequest(conn,L"POST",L"/repos/metrocitycentre/SC4IconStudio/issues",0,0,0,0x00800000);
 if(!req)goto done;
 /* Disable redirects so credentials never follow a different endpoint. */
 U disable=2; if(!WinHttpSetOption(req,63,&disable,sizeof(disable)))goto done;
 if(!WinHttpSendRequest(req,headers,(U)-1,payload,n,n,0)||!WinHttpReceiveResponse(req,0))goto done;
 U size=sizeof(sfHttpStatus);
 if(!WinHttpQueryHeaders(req,0x20000013,0,&sfHttpStatus,&size,0))goto done;
 if(sfHttpStatus!=201)goto done;
 sfResult=1;
 U got=0,used=0;
 while(used<sizeof(response)-1&&WinHttpReadData(req,response+used,sizeof(response)-1-used,&got)&&got)used+=got;
 response[used]=0;
 char url[256];if(findstring(response,"html_url",url,sizeof(url))){
  const char prefix[]="https://github.com/metrocitycentre/SC4IconStudio/issues/";
  int i=0;while(prefix[i]&&url[i]==prefix[i])i++;
  if(!prefix[i])ascii(sfIssueUrl,url,COUNT(sfIssueUrl));
 }
 done:
 if(req)WinHttpCloseHandle(req);if(conn)WinHttpCloseHandle(conn);if(session)WinHttpCloseHandle(session);
 wipe(sfAuth,sizeof(sfAuth));wipe(headers,sizeof(headers));wipe(payload,sizeof(payload));wipe(sfEdited,sizeof(sfEdited));
 PostMessageW(mainwin,0x8007,0,0);return 0;
}
static void sfsubmit(void){
 if(sfSending)return;
 GetWindowTextW(sfToken,sfAuth,COUNT(sfAuth));
 int n=len(sfAuth),ok=n>=10&&n<COUNT(sfAuth)-1;
 for(int i=0;i<n;i++){W c=sfAuth[i];if(!((c>='a'&&c<='z')||(c>='A'&&c<='Z')||(c>='0'&&c<='9')||c=='_'||c=='-'||c=='.'))ok=0;}
 if(!ok){wipe(sfAuth,sizeof(sfAuth));MessageBoxW(dialogwin,L"Enter a GitHub token with Issues write permission, or use Open in browser.",L"GitHub support",0x30);return;}
 GetWindowTextW(sfReview,sfEdited,COUNT(sfEdited));SetWindowTextW(sfToken,L"");
 sfSending=1;EnableWindow(sfReview,0);EnableWindow(sfToken,0);
 extern H GetDlgItem(H,int);
 EnableWindow(GetDlgItem(dialogwin,510),0);EnableWindow(GetDlgItem(dialogwin,511),0);EnableWindow(sfBrowser,0);
 SetWindowTextW(dialogwin,L"Submitting to GitHub...");
 H t=CreateThread(0,0,sfissueworker,0,0,0);
 if(t){CloseHandle(t);return;}
 wipe(sfAuth,sizeof(sfAuth));sfResult=0;sfHttpStatus=0;PostMessageW(mainwin,0x8007,0,0);
}
static void sfsubmitted(void){
 sfSending=0;if(!dialogwin||dialogKind!=4)return;
 if(sfResult){
  logline("GitHub issue created");closedialog();status(L"GitHub issue submitted.");
  if(sfIssueUrl[0])ShellExecuteW(mainwin,L"open",sfIssueUrl,0,0,1);
  else MessageBoxW(mainwin,L"Your GitHub issue was created.",L"GitHub support",0x40);
  return;
 }
 extern H GetDlgItem(H,int);
 EnableWindow(sfReview,1);EnableWindow(sfToken,1);
 EnableWindow(GetDlgItem(dialogwin,510),1);EnableWindow(GetDlgItem(dialogwin,511),1);EnableWindow(sfBrowser,1);
 SetWindowTextW(dialogwin,L"Review Problem Report");
 W msg[160];copy(msg,L"GitHub submission failed",COUNT(msg));
 if(sfHttpStatus){cat(msg,L" (HTTP ",COUNT(msg));W num[16]={0};addnum(num,sfHttpStatus,16);cat(msg,num,COUNT(msg));cat(msg,L")",COUNT(msg));}
 cat(msg,L". Check access and token permissions. If the connection failed after sending, check GitHub for the issue before retrying.",COUNT(msg));
 MessageBoxW(dialogwin,msg,L"GitHub support",0x30);logline("GitHub issue submission failed");
}
