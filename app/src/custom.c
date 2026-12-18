/* Included by main.c. Generative prompts always request new vector artwork from Ollama. */
extern int WideCharToMultiByte(U,U,const W*,int,char*,int,const char*,int*);
extern H WinHttpOpen(const W*,U,const W*,const W*,U),WinHttpConnect(H,const W*,unsigned short,U);
extern H WinHttpOpenRequest(H,const W*,const W*,const W*,const W*,const W**,U);
extern int WinHttpSetTimeouts(H,int,int,int,int),WinHttpSendRequest(H,const W*,U,void*,U,U,UP);
extern int WinHttpReceiveResponse(H,void*),WinHttpReadData(H,void*,U,U*),WinHttpCloseHandle(H);
extern H CreateThread(void*,UP, U (*)(void*),void*,U,U*);
extern int PostMessageW(H,U,UP,IP);
static H textedit,aicheck,statuswin;
static W customText[256];
static unsigned char customSprite[3872],hiMask[176*176];
static int customActive,dirty,busy;
static int aiReady,modelUsed,vectorAttempt;
static char menuContext[160],requestText[1024],reply[32768],drawing[4096];
static int clamp(int v,int a,int b){return v<a?a:v>b?b:v;}
static const char* skip(const char*p){while(*p==' '||*p=='\t'||*p=='\r'||*p=='\n')p++;return p;}
static int number(const char**pp){
 const char*p=skip(*pp);if(*p<'0'||*p>'9'){*pp=p;return -1;}
 int n=0;while(*p>='0'&&*p<='9'){n=clamp(n*10+*p-'0',0,1000);p++;}
 *pp=p;return n;
}
static int inside(int x,int y,int *v,int n){
 int hit=0;for(int i=0,j=n-1;i<n;j=i++){
  int xi=v[2*i],yi=v[2*i+1],xj=v[2*j],yj=v[2*j+1];
  if((yi>y)!=(yj>y)&&x<(xj-xi)*(y-yi)/(yj-yi)+xi)hit=!hit;
 }return hit;
}
static int nearline(int x,int y,int ax,int ay,int bx,int by,int width){
 int dx=bx-ax,dy=by-ay,px=x-ax,py=y-ay,l=dx*dx+dy*dy,d=px*dx+py*dy;
 if(!l||d<=0)return 4*(px*px+py*py)<=width*width;
 if(d>=l){px=x-bx;py=y-by;return 4*(px*px+py*py)<=width*width;}
 IP cross=(IP)px*dy-(IP)py*dx;
 return 4*cross*cross<=(IP)width*width*l;
}
static int renderdrawing(void){
 memset(hiMask,0,sizeof(hiMask));const char*p=drawing;int shapes=0;
 while(*(p=skip(p))&&shapes<64){
  int type=*p++;if(type<'A'||type>'Z')return 0;
  int v[32],n=0;p=skip(p);
  while(*p&&*p!=';'&&n<32){int a=number(&p);if(a<0||a>100)return 0;v[n++]=a;p=skip(p);}
  if(*p==';')p++;else if(*p)return 0;
  if(!((type=='C'||type=='H')&&n==3)&&!((type=='R'||type=='Q'||type=='E'||type=='O')&&n==4)
   &&!(type=='L'&&n==5)&&!(type=='B'&&n==7)&&!(type=='P'&&n>=6&&n%2==0))return 0;
  shapes++;
  for(int yy=32;yy<144;yy++)for(int xx=32;xx<144;xx++){
   int x=(xx-32)*100/112,y=(yy-32)*100/112,hit=0;
   if(type=='C'||type=='H'){int dx=x-v[0],dy=y-v[1];hit=dx*dx+dy*dy<=v[2]*v[2];}
   if(type=='R'||type=='Q')hit=x>=v[0]&&y>=v[1]&&x<v[0]+v[2]&&y<v[1]+v[3];
   if((type=='E'||type=='O')&&v[2]&&v[3]){IP dx=x-v[0],dy=y-v[1],rx=v[2],ry=v[3];hit=dx*dx*ry*ry+dy*dy*rx*rx<=rx*rx*ry*ry;}
   if(type=='L')hit=nearline(x,y,v[0],v[1],v[2],v[3],v[4]);
   if(type=='B'){
    int ax=v[0],ay=v[1];
    for(int t=1;t<=12&&!hit;t++){
     int u=12-t,bx=(u*u*v[0]+2*u*t*v[2]+t*t*v[4]+72)/144;
     int by=(u*u*v[1]+2*u*t*v[3]+t*t*v[5]+72)/144;
     hit=nearline(x,y,ax,ay,bx,by,v[6]);ax=bx;ay=by;
    }
   }
   if(type=='P')hit=inside(x,y,v,n/2);
   if(hit)hiMask[yy*176+xx]=(type=='H'||type=='Q'||type=='O')?0:255;
  }
 }
 if(!shapes||*skip(p))return 0;
 unsigned char fg[44*44];int total=0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int t=0;for(int j=0;j<4;j++)for(int i=0;i<4;i++)t+=hiMask[(y*4+j)*176+x*4+i];
  fg[y*44+x]=(unsigned char)((t+8)/16);total+=fg[y*44+x];
 }
 int visible=0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int dx=x-22,dy=y-22;if(dx*dx+dy*dy<=14*14)visible+=fg[y*44+x];
 }
 /* Reject empty, nearly solid, or heavily clipped artwork. */
 if(total<9000||visible<9000||visible*100<total*85||visible>140000)return 0;
 for(int y=0;y<44;y++)for(int x=0;x<44;x++){
  int s=0;for(int j=-1;j<=1;j++)for(int i=-1;i<=1;i++){
   int xx=x-1+i,yy=y-2+j;if(xx>=0&&xx<44&&yy>=0&&yy<44)s+=fg[yy*44+xx];
  }
  int k=(y*44+x)*2;int dx=x-22,dy=y-22;
  customSprite[k]=(dx*dx+dy*dy<=14*14)?fg[y*44+x]:0;
  customSprite[k+1]=(dx*dx+dy*dy<=14*14)?(unsigned char)(s*72/900):0;
 }
 return 1;
}
static int findstring(const char*src,const char*key,char*out,int cap){
 int kl=0;while(key[kl])kl++;
 for(int i=0;src[i];i++){
  if(src[i]!='"')continue;int j=0;while(j<kl&&src[i+1+j]==key[j])j++;
  if(j!=kl||src[i+1+j]!='"')continue;
  const char*p=skip(src+i+2+j);if(*p++!=':')continue;p=skip(p);if(*p++!='"')return 0;
  int n=0;while(*p&&*p!='"'&&n<cap-1){
   int c=(unsigned char)*p++;if(c=='\\'){c=(unsigned char)*p++;if(c=='n')c='\n';else if(c=='r')c='\r';else if(c=='t')c='\t';else if(c=='u')return 0;}
   out[n++]=(char)c;
  }out[n]=0;return *p=='"';
 }return 0;
}
extern int WinHttpQueryHeaders(H,U,const W*,void*,U*,U*);
#include "stream.c"
/* Accept common separators and a single trailing period from small models. */
static void normalizedrawing(void){
 int dst=0;
 for(int i=0;drawing[i];i++){
  char c=drawing[i];
  if(c==',')c=' ';
  if(c=='\r'||c=='\n'){
   int j=i+1;while(drawing[j]==' '||drawing[j]=='\r'||drawing[j]=='\n'||drawing[j]=='\t')j++;
   if(drawing[j]>='A'&&drawing[j]<='Z'&&dst&&drawing[dst-1]!=';')c=';';
   else c=' ';
  }
  if(c=='.'&&!drawing[i+1])break;
  drawing[dst++]=c;
 }
 drawing[dst]=0;
}

static char body[32768];
static int append(char*d,int pos,int cap,const char*s){
 while(*s&&pos<cap-1)d[pos++]=*s++;d[pos]=0;return pos;
}
static int jsontext(char*d,int n,int cap,const char*s){
 for(int i=0;s[i]&&n<cap-3;i++){
  unsigned char c=s[i];
  if(c=='"'||c=='\\')d[n++]='\\';
  if(c<32)c=' ';d[n++]=(char)c;
 }
 d[n]=0;return n;
}
static W failure[256];
static void failwith(const W*s,const char*log){copy(failure,s,256);logline(log);}
static void logdetail(const char*prefix,const char*value){
 char line[700];int n=append(line,0,sizeof(line),prefix);
 for(int i=0;value[i]&&n<sizeof(line)-1;i++){unsigned char c=value[i];line[n++]=(c<32||c==127)?' ':c;}line[n]=0;logline(line);
}
/* The model writes a sequence of filled and subtractive vector primitives.
   Coordinates are on a 100 x 100 canvas, with the origin at the top left.
   No model-supplied code, markup, or file paths are executed. */
static void builddrawingrequest(int attempt,const char*reason){
 static const char instructions[]=
 "You are a skilled pictogram designer. Draw the specific subject described by the user as NEW vector artwork. "
 "Create a clear, recognizable flat white silhouette for a tiny 28 pixel city-building menu icon. "
 "Use strong distinctive outlines and a few large negative spaces. Avoid tiny details, text, letters, shading, frames, and backgrounds. "
 "Keep all artwork inside a circle centered at 50,50 with radius 43. Use the actual defining features of the subject; for a named landmark depict its distinctive architecture. "
 "Return a JSON object with one string property drawing. The string is a sequence of commands separated by semicolons. "
 "All coordinates and sizes are integers from 0 to 100. Commands: "
 "R x y width height = filled rectangle; C x y radius = filled circle; E x y radiusX radiusY = filled ellipse; "
 "P x1 y1 x2 y2 x3 y3 [more x y pairs] = filled polygon, maximum 16 points; "
 "L x1 y1 x2 y2 width = thick line; B x1 y1 controlX controlY x2 y2 width = quadratic curve; "
 "H x y radius = erase circle; Q x y width height = erase rectangle; O x y radiusX radiusY = erase ellipse. "
 "Commands draw in order, so erase windows or holes after filling. Use 3 to 20 commands. "
 "Example lighthouse: P 38 78 43 32 57 32 62 78; R 35 26 30 6; P 34 24 50 12 66 24; R 33 78 34 6; Q 45 40 10 8. "
 "Example bicycle: C 25 66 17; H 25 66 12; C 75 66 17; H 75 66 12; L 25 66 43 42 4; "
 "L 43 42 58 66 4; L 58 66 25 66 4; L 58 66 67 40 4; L 67 40 75 66 4; L 60 38 73 38 4. "
 "Do not return a catalogue name or an explanation. Return only the JSON object.";
 int n=append(body,0,sizeof(body),"{\"model\":\"llama3.2:3b\",\"stream\":true,\"keep_alive\":\"5m\","
  "\"options\":{\"num_predict\":800,\"temperature\":");
 n=append(body,n,sizeof(body),attempt==0?"0.2":attempt==1?"0.4":"0.6");
 n=append(body,n,sizeof(body),"},\"format\":{\"type\":\"object\",\"properties\":{\"drawing\":{\"type\":\"string\"}},"
  "\"required\":[\"drawing\"],\"additionalProperties\":false},\"system\":\"");
 n=jsontext(body,n,sizeof(body),instructions);
 n=append(body,n,sizeof(body),"\",\"prompt\":\"");
 n=jsontext(body,n,sizeof(body),requestText);
 if(menuContext[0]){n=append(body,n,sizeof(body),". Menu context: ");n=jsontext(body,n,sizeof(body),menuContext);}
 if(attempt>0){
  n=append(body,n,sizeof(body),". Previous attempt was invalid: ");
  n=jsontext(body,n,sizeof(body),reason);
  n=append(body,n,sizeof(body),". Redraw using only the specified commands and integer arguments, keeping all shapes inside the circle.");
  if(drawing[0]){
   n=append(body,n,sizeof(body),". Previous drawing: ");
   char excerpt[501];int k=0;while(drawing[k]&&k<500){excerpt[k]=drawing[k];k++;}excerpt[k]=0;
   n=jsontext(body,n,sizeof(body),excerpt);
  }
 }
 append(body,n,sizeof(body),"\"}");
}
static int ollama(void){
 generatedFallback=0;
 logdetail("Icon prompt: ",requestText);
 static char response[8192],reason[160];

 reason[0]=0;
 for(int attempt=0;attempt<3;attempt++){
  if(cancelled())return 0;
  __atomic_store_n(&vectorAttempt,attempt+1,__ATOMIC_RELEASE);
  PostMessageW(mainwin,0x8004,0,0);
  logcode("Vector generation attempt: ",attempt+1);
  builddrawingrequest(attempt,reason);
  int bytes=0;while(body[bytes])bytes++;logcode("Generation request bytes: ",bytes);
  __atomic_store_n(&streamChars,0,__ATOMIC_RELEASE);
  response[0]=drawing[0]=0;
  if(!streamrequest(body,response,sizeof(response))){
   if(!cancelled()){
    logline(pingollama()?"Ollama health check succeeded after failure":"Ollama health check failed after generation");
    failwith(L"Ollama generation failed or timed out. See the log for details.","Generation stream failed");
   }
   return 0;
  }
  if(findstring(response,"drawing",drawing,sizeof(drawing))){
   normalizedrawing();
   logdetail("Generated vector: ",drawing);
   if(renderdrawing()){
    logline("Generated vector validated and rendered");return 1;
   }
   append(reason,0,sizeof(reason),"invalid commands, empty or clipped silhouette");
  }else{
   logdetail("Invalid model response: ",response);
   append(reason,0,sizeof(reason),"response did not contain a drawing string");
  }
  logdetail("Vector validation failed: ",reason);
 }
 failwith(L"Ollama could not produce a valid vector after three attempts. See the log for details.","Vector generation exhausted retries");
 return 0;
}
static U aiworker(void*unused){
 UP start=GetTickCount64();int ok=ollama();
 logcode("Generation elapsed milliseconds: ",(U)(GetTickCount64()-start));
 logcode("Generation received characters: ",(U)__atomic_load_n(&streamChars,__ATOMIC_ACQUIRE));
 PostMessageW(mainwin,0x8001,ok,0);return 0;
}
