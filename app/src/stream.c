/* One asynchronous WinHTTP request at a time. The worker owns all handles.
   Callback state stays alive until HANDLE_CLOSING confirms teardown. */
extern H CreateEventW(void*,int,int,const W*);
extern int SetEvent(H),ResetEvent(H),WinHttpSetOption(H,U,void*,U);
extern U WaitForSingleObject(H,U);
extern UP GetTickCount64(void);
typedef void (*HTTP_CALLBACK)(H,UP,U,void*,U);
extern HTTP_CALLBACK WinHttpSetStatusCallback(H,HTTP_CALLBACK,U,UP);
extern U GetLastError(void);
typedef struct {H event,closed;volatile U result,bytes,error;} StreamState;
static StreamState streamState;
static volatile int cancelGeneration;
static UP lastProgress;
static UP generationBudget=42000;
static int streamChars;
static void httpcallback(H h,UP context,U code,void*info,U length){
 StreamState*s=(StreamState*)context;if(!s)return;
 if(code==0x00000800){SetEvent(s->closed);return;}
 if(code==0x00200000){s->error=info?*(U*)((char*)info+8):1;s->result=code;SetEvent(s->event);}
 else if(code==0x00400000||code==0x00020000||code==0x00080000){
  s->bytes=length;s->result=code;SetEvent(s->event);
 }
}
static int cancelled(void){return __atomic_load_n(&cancelGeneration,__ATOMIC_ACQUIRE);}
static int awaithttp(U expected,UP deadline){
 for(;;){
  if(cancelled())return 0;if(GetTickCount64()>=deadline){streamState.error=12002;return 0;}
  U w=WaitForSingleObject(streamState.event,100);
  if(w==0)return streamState.result==expected;
  if(w!=258)return 0;
 }
}
static void preparewait(void){ResetEvent(streamState.event);streamState.result=streamState.bytes=streamState.error=0;}
static int streamrequest(const char*body,char*output,int cap){
 H session=0,conn=0,req=0;int ok=0,callbackSet=0,used=0,lineLen=0,done=0;
 const char *stage="create events";
 static char line[8192],piece[4096],buf[2048];
 UP deadline=GetTickCount64()+generationBudget;
 memset(&streamState,0,sizeof(streamState));streamState.event=CreateEventW(0,1,0,0);streamState.closed=CreateEventW(0,1,0,0);
 if(!streamState.event||!streamState.closed)goto cleanup;
 stage="open session";session=WinHttpOpen(L"SC4 Icon Studio/0.2.3",1,0,0,0x10000000);if(!session)goto cleanup;
 WinHttpSetTimeouts(session,5000,10000,600000,600000);
 stage="connect";conn=WinHttpConnect(session,L"127.0.0.1",11434,0);if(!conn)goto cleanup;
 stage="open request";req=WinHttpOpenRequest(conn,L"POST",L"/api/generate",0,0,0,0);if(!req)goto cleanup;
 UP context=(UP)&streamState;
 stage="configure callback";if(!WinHttpSetOption(req,45,&context,sizeof(context)))goto cleanup;
 if(WinHttpSetStatusCallback(req,httpcallback,0x006a0c00,0)==(HTTP_CALLBACK)(IP)-1)goto cleanup;
 callbackSet=1;
 int n=0;while(body[n])n++;
 stage="send request";preparewait();
 if(!WinHttpSendRequest(req,L"Content-Type: application/json\r\n",(U)-1,(void*)body,n,n,context)){streamState.error=GetLastError();goto cleanup;}
 if(!awaithttp(0x00400000,deadline))goto cleanup;
 stage="receive headers";preparewait();
 if(!WinHttpReceiveResponse(req,0)){streamState.error=GetLastError();goto cleanup;}
 if(!awaithttp(0x00020000,deadline))goto cleanup;
 stage="check HTTP status";U statusCode=0,size=sizeof(statusCode);
 if(!WinHttpQueryHeaders(req,0x20000013,0,&statusCode,&size,0)||statusCode<200||statusCode>=300){
  logcode("Generation HTTP status: ",statusCode);goto cleanup;
 }
 logcode("Generation HTTP status: ",statusCode);
 output[0]=0;
 while(!done&&!cancelled()){
  stage="read stream";preparewait();
  if(!WinHttpReadData(req,buf,sizeof(buf),0)){streamState.error=GetLastError();goto cleanup;}
  if(!awaithttp(0x00080000,deadline))goto cleanup;
  U got=streamState.bytes;if(!got)break;
  if(got>sizeof(buf))goto cleanup;
  for(U i=0;i<got;i++){
   char ch=buf[i];
   if(ch!='\n'){if(lineLen>=sizeof(line)-1)goto cleanup;line[lineLen++]=ch;continue;}
   line[lineLen]=0;lineLen=0;
   if(findstring(line,"error",piece,sizeof(piece))){logline("Ollama returned a streaming error");goto cleanup;}
   if(findstring(line,"response",piece,sizeof(piece))){
    int k=0;while(piece[k]){if(used>=cap-1)goto cleanup;output[used++]=piece[k++];}output[used]=0;
    __atomic_store_n(&streamChars,used,__ATOMIC_RELEASE);
    UP now=GetTickCount64();if(now-lastProgress>=250){lastProgress=now;PostMessageW(mainwin,0x8004,0,0);}
   }
   const char*p=line;while(*p){if(*p=='"'&&p[1]=='d'&&p[2]=='o'&&p[3]=='n'&&p[4]=='e'&&p[5]=='"'){
    p=skip(p+6);if(*p==':'&&*skip(p+1)=='t')done=1;break;
   }p++;}
  }
 }
 ok=done&&used&&!cancelled();
 cleanup:
 if(!ok&&!cancelled()){logline(stage);if(streamState.error)logcode("Generation WinHTTP callback error: ",streamState.error);else logline("Generation stream ended or failed before completion");}
 if(req){WinHttpCloseHandle(req);if(callbackSet&&streamState.closed)WaitForSingleObject(streamState.closed,0xffffffffu);}
 if(conn)WinHttpCloseHandle(conn);if(session)WinHttpCloseHandle(session);
 if(streamState.event)CloseHandle(streamState.event);if(streamState.closed)CloseHandle(streamState.closed);
 return ok;
}
