extern U SearchPathW(const W*,const W*,const W*,U,W*,W**),GetEnvironmentVariableW(const W*,W*,U);
extern void Sleep(U);
extern U GetLastError(void);
extern int WinHttpQueryHeaders(H,U,const W*,void*,U*,U*);
typedef struct {U cb;W *reserved,*desktop,*title;U x,y,xc,yc,charsx,charsy,fill,flags;W show,reserved2;void *reservedptr;H input,output,error;} STARTUP;
typedef struct {H process,thread;U pid,tid;} PROCESSINFO;
extern H CreateJobObjectW(void*,const W*);
extern int SetInformationJobObject(H,int,void*,U),AssignProcessToJobObject(H,H);
extern int CreateProcessW(const W*,W*,void*,void*,int,U,void*,const W*,STARTUP*,PROCESSINFO*);
extern U ResumeThread(H);
extern int TerminateProcess(H,U);
static H serverJob,serverProcess;
static int starting,installed,running,hasModel;
static W ollamaVersion[64]=L"Ollama unavailable";
static U lastHttp;
static int httprequest(const W *verb,const W *path,const char *data,int timeout,char *out,int cap){
 H s=WinHttpOpen(L"SC4 Icon Studio/0.2.0",1,0,0,0),c=0,r=0;int ok=0;lastHttp=0;
 if(!s)return 0;
 WinHttpSetTimeouts(s,timeout,timeout,timeout,timeout);
 c=WinHttpConnect(s,L"127.0.0.1",11434,0);if(!c)goto done;
 r=WinHttpOpenRequest(c,verb,path,0,0,0,0);if(!r)goto done;
 int n=0;if(data)while(data[n])n++;
 if(!WinHttpSendRequest(r,data?L"Content-Type: application/json\r\n":0,data?(U)-1:0,(void*)data,n,n,0)||!WinHttpReceiveResponse(r,0))goto done;
 U sz=sizeof(lastHttp);
 if(!WinHttpQueryHeaders(r,0x20000013,0,&lastHttp,&sz,0)||lastHttp<200||lastHttp>=300)goto done;
 if(out&&cap>1){
  U used=0,got=0;while(used<(U)cap-1){
   if(!WinHttpReadData(r,out+used,cap-1-used,&got))goto done;
   if(!got)break;used+=got;
  }out[used]=0;
 }
 ok=1;
 done:if(!ok&&data){if(lastHttp)logcode("Ollama HTTP status: ",lastHttp);else logcode("Ollama WinHTTP error: ",GetLastError());}
 if(r)WinHttpCloseHandle(r);if(c)WinHttpCloseHandle(c);WinHttpCloseHandle(s);return ok;
}
static int hasliteral(const char*s,const char*needle){
 for(int i=0;s[i];i++){int j=0;while(needle[j]&&s[i+j]==needle[j])j++;if(!needle[j])return 1;}return 0;
}
static int pingollama(void){
 char data[256],version[128];
 if(!httprequest(L"GET",L"/api/version",0,900,data,sizeof(data))||!findstring(data,"version",version,sizeof(version))||!version[0])return 0;
 ascii(ollamaVersion,version,64);return 1;
}
static int findollama(W *path){
 U n=SearchPathW(0,L"ollama.exe",0,1024,path,0);if(n&&n<1024)return 1;
 n=GetEnvironmentVariableW(L"LOCALAPPDATA",path,1024);
 if(n&&n<980){cat(path,L"\\Programs\\Ollama\\ollama.exe",1024);if(GetFileAttributesW(path)!=-1)return 1;}
 n=GetEnvironmentVariableW(L"ProgramFiles",path,1024);
 if(n&&n<980){cat(path,L"\\Ollama\\ollama.exe",1024);if(GetFileAttributesW(path)!=-1)return 1;}
 return 0;
}
static int checkmodel(void){
 static char tags[65536];
 return httprequest(L"GET",L"/api/tags",0,2500,tags,sizeof(tags))&&hasliteral(tags,"\"llama3.2:3b\"");
}
static void endowned(void){
 if(serverJob){CloseHandle(serverJob);serverJob=0;}
 if(serverProcess){CloseHandle(serverProcess);serverProcess=0;}
}
static int launchollama(void){
 static W path[1024],cmd[1050];path[0]=cmd[0]=0;
 if(!findollama(path))return 0;
 H job=CreateJobObjectW(0,0);if(!job)return -1;
 unsigned char limits[144]={0};*(U*)(limits+16)=0x2000;
 if(!SetInformationJobObject(job,9,limits,sizeof(limits))){CloseHandle(job);return -1;}
 cat(cmd,L"\"",1050);cat(cmd,path,1050);cat(cmd,L"\" serve",1050);
 STARTUP si={0};si.cb=sizeof(si);PROCESSINFO pi={0};
 if(!CreateProcessW(path,cmd,0,0,0,0x08000004,0,0,&si,&pi)){CloseHandle(job);return -1;}
 if(!AssignProcessToJobObject(job,pi.process)){TerminateProcess(pi.process,1);CloseHandle(pi.thread);CloseHandle(pi.process);CloseHandle(job);return -1;}
 if(ResumeThread(pi.thread)==(U)-1){CloseHandle(pi.thread);CloseHandle(pi.process);CloseHandle(job);return -1;}
 CloseHandle(pi.thread);serverJob=job;serverProcess=pi.process;
 for(int i=0;i<40;i++){if(pingollama())return 2;Sleep(400);}
 endowned();return -1;
}
static int loadmodel(void){
 char answer[1024];
 return httprequest(L"POST",L"/api/generate","{\"model\":\"llama3.2:3b\",\"stream\":false,\"keep_alive\":\"5m\"}",180000,answer,sizeof(answer));
}
static U startworker(void*mode){
 if((IP)mode==0){
  W path[1024];installed=findollama(path);running=pingollama();hasModel=running?checkmodel():0;
  PostMessageW(mainwin,0x8003,0,0);return 0;
 }
 int result=pingollama()?1:launchollama();
 if(result>0){running=1;installed=1;hasModel=checkmodel();if(!hasModel)result=-2;
  else if(!loadmodel())result=-3;
 }
 PostMessageW(mainwin,0x8002,(UP)(IP)result,0);return 0;
}
static void startai(void){
 if(starting||aiReady)return;
 starting=1;aicontrols();status(L"Starting Ollama and loading llama3.2:3b...");
 H t=CreateThread(0,0,startworker,(void*)1,0,0);
 if(t){CloseHandle(t);return;}
 starting=0;pendingGenerate=0;aicontrols();
 status(L"Could not start the Ollama worker.");logline("Ollama worker creation failed");
}
static void stopai(void){
 if(serverJob){endowned();running=0;}
 else if(modelUsed&&aiReady){
  httprequest(L"POST",L"/api/generate","{\"model\":\"llama3.2:3b\",\"keep_alive\":0,\"stream\":false}",1500,0,0);
 }
 modelUsed=0;aiReady=0;
}
static void aistartresult(IP result){
 starting=0;
 if(result>0){aiReady=1;modelUsed=1;status(L"Ready · llama3.2:3b loaded");logline("Ollama model loaded");}
 else{
  aiReady=0;
  const W*why=result==-2?L"Model missing. Run: ollama pull llama3.2:3b":result==-3?L"Model failed to load. See log and README.":result==0?L"Ollama not found. Install it in File > Settings.":L"Ollama failed to start. See README and log.";
  status(why);logline("Ollama startup or model load failed");if(!launchingAutomatically||pendingGenerate)MessageBoxW(mainwin,why,L"Generative Prompts",0x30);
 }
 aicontrols();
}
