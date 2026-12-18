/* Local reporting wizard. Nothing leaves the machine in this UI phase.
   Replace sfdeliver with the reviewed service integration when available. */
extern H GetWindowDC(H),CreateCompatibleDC(H),CreateCompatibleBitmap(H,int,int);
extern int GetWindowRect(H,RECT*),PrintWindow(H,H,U),BitBlt(H,int,int,int,int,H,int,int,U),DeleteDC(H),ReleaseDC(H,H);
extern int GdipCreateBitmapFromFile(const W*,H*),GdipCreateBitmapFromHBITMAP(H,H,H*),GdipSaveImageToFile(H,const W*,const GUID*,void*);
extern int GdipDisposeImage(H),GdipCreateFromHDC(H,H*),GdipDrawImageRectI(H,H,int,int,int,int),GdipDeleteGraphics(H);
extern int GetSaveFileNameW(OPENFILE*);
static H sfGroup[3][48],sfNavBack,sfNavNext,sfPrivacy,sfReview,sfShotCheck,sfLogCheck,sfSystemCheck,sfDiag;
static H sfType,sfTitle,sfDescription,sfSteps,sfExpected,sfActual,sfSeverity,sfEmail,sfGithub,sfSim;
static int sfCounts[3],sfStep,sfHasShot,sfValid;
static W sfShotPath[1024],sfReport[24000],sfDiagnostics[10000];
static H sfShotImage;
static H sfadd(int page,const W*cls,const W*txt,U style,int x,int y,int w,int h,int id){
 H c=child(dialogwin,cls,txt,style,x,y,w,h,id);
 if(sfCounts[page]<48)sfGroup[page][sfCounts[page]++]=c;
 return c;
}
static H sflabel(int page,const W*t,int x,int y,int w){return sfadd(page,L"STATIC",t,0,x,y,w,21,0);}
static H sfedit(int page,int x,int y,int w,int h,int id,int multiline){
 return sfadd(page,L"EDIT",L"",0x00810080|(multiline?0x00200044:0),x,y,w,h,id);
}
static int sfchecked(H c){return SendMessageW(c,0xf0,0,0)==1;}
static void sfappend(const W*s){cat(sfReport,s,COUNT(sfReport));}
static void sffield(const W*label,H c){
 W b[2048];GetWindowTextW(c,b,COUNT(b));sfappend(label);sfappend(b[0]?b:L"(not provided)");sfappend(L"\r\n");
}
static void sfhide(void){
 for(int p=0;p<3;p++)for(int i=0;i<sfCounts[p];i++)ShowWindow(sfGroup[p][i],p==sfStep?5:0);
}
static void sfshotclear(void){
 if(sfShotImage)GdipDisposeImage(sfShotImage);sfShotImage=0;sfHasShot=0;sfShotPath[0]=0;
}
static int sfshotload(void){
 H image=0;if(GdipCreateBitmapFromFile(sfShotPath,&image))return 0;
 if(sfShotImage)GdipDisposeImage(sfShotImage);sfShotImage=image;sfHasShot=1;
 if(dialogwin)InvalidateRect(dialogwin,0,1);return 1;
}
static int sfcapture(void){
 RECT r;if(!GetWindowRect(mainwin,&r))return 0;
 int w=r.r-r.l,h=r.b-r.t;if(w<1||h<1||w>8000||h>8000)return 0;
 H dc=GetWindowDC(mainwin),mem=dc?CreateCompatibleDC(dc):0;
 H bmp=mem?CreateCompatibleBitmap(dc,w,h):0,old=bmp?SelectObject(mem,bmp):0,img=0;int ok=0;
 if(bmp){
  int drawn=PrintWindow(mainwin,mem,2);if(!drawn)drawn=BitBlt(mem,0,0,w,h,dc,0,0,0x00cc0020);
  if(drawn&&!GdipCreateBitmapFromHBITMAP(bmp,0,&img)){
   GUID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
   ST t;GetLocalTime(&t);char a[24];datestamp(a,&t);a[10]='-';digits(a+11,t.hour,2);digits(a+13,t.minute,2);digits(a+15,t.second,2);a[17]=0;
   copy(sfShotPath,exe,COUNT(sfShotPath));int n=len(sfShotPath);while(n&&sfShotPath[n-1]!='\\'&&sfShotPath[n-1]!='/')n--;sfShotPath[n]=0;
   W stamp[24];ascii(stamp,a,COUNT(stamp));cat(sfShotPath,L"SC4-Support-",COUNT(sfShotPath));cat(sfShotPath,stamp,COUNT(sfShotPath));cat(sfShotPath,L".png",COUNT(sfShotPath));
   ok=!GdipSaveImageToFile(img,sfShotPath,&png,0);GdipDisposeImage(img);
  }
  SelectObject(mem,old);DeleteObject(bmp);
 }
 if(mem)DeleteDC(mem);if(dc)ReleaseDC(mainwin,dc);
 return ok&&sfshotload();
}
typedef struct {U size,major,minor,build,platform;W csd[128];} SFOSVERSION;
extern H GetProcAddress(H,const char*);
static void sfdiagnostics(void){
 sfDiagnostics[0]=0;cat(sfDiagnostics,L"SC4 Icon Studio 0.3.0\r\nWindows x64\r\nOllama: ",COUNT(sfDiagnostics));
 cat(sfDiagnostics,running?ollamaVersion:L"Not running",COUNT(sfDiagnostics));
 typedef int (*OSVERSIONFN)(SFOSVERSION*);
 OSVERSIONFN ver=(OSVERSIONFN)GetProcAddress(GetModuleHandleW(L"ntdll.dll"),"RtlGetVersion");
 SFOSVERSION os={0};os.size=sizeof(os);
 if(ver&&ver(&os)==0){W n[24]={0};cat(sfDiagnostics,L"\r\nWindows build: ",COUNT(sfDiagnostics));addnum(n,os.build,COUNT(n));cat(sfDiagnostics,n,COUNT(sfDiagnostics));}
 cat(sfDiagnostics,L"\r\nRecent status: ",COUNT(sfDiagnostics));cat(sfDiagnostics,statusText,COUNT(sfDiagnostics));
 if(sfchecked(sfLogCheck)){
  cat(sfDiagnostics,L"\r\n\r\nRecent log\r\n",COUNT(sfDiagnostics));
  H f=CreateFileW(logpath,0x80000000u,3,0,3,0x80,0);
  if(f!=(H)(IP)-1){
   static char raw[6145];static W wide[6145];U size=GetFileSize(f,0),got=0;
   if(size>6144){SetFilePointer(f,(IP)(size-6144),0,0);size=6144;}
   if(ReadFile(f,raw,size,&got,0)){raw[got]=0;ascii(wide,raw,COUNT(wide));cat(sfDiagnostics,wide,COUNT(sfDiagnostics));}
   CloseHandle(f);
  }else cat(sfDiagnostics,L"Log unavailable.",COUNT(sfDiagnostics));
 }
 SetWindowTextW(sfDiag,sfDiagnostics);
}
static void sfbuild(void){
 sfReport[0]=0;sfappend(L"## Issue details\r\n");
 sffield(L"Type: ",sfType);sffield(L"Title: ",sfTitle);sffield(L"Description: ",sfDescription);
 sffield(L"Steps to reproduce: ",sfSteps);sffield(L"Expected: ",sfExpected);sffield(L"Actual: ",sfActual);
 sffield(L"Severity: ",sfSeverity);sffield(L"Email: ",sfEmail);sffield(L"GitHub: ",sfGithub);sffield(L"Simtropolis: ",sfSim);
 ST t;GetLocalTime(&t);char a[32];datestamp(a,&t);a[10]=' ';digits(a+11,t.hour,2);a[13]=':';digits(a+14,t.minute,2);a[16]=0;
 W wt[32];ascii(wt,a,COUNT(wt));sfappend(L"\r\nReported: ");sfappend(wt);
 if(sfchecked(sfSystemCheck)||sfchecked(sfLogCheck)){sfappend(L"\r\n\r\n## Diagnostics\r\n");sfappend(sfDiagnostics);}
 if(sfchecked(sfShotCheck)&&sfHasShot){sfappend(L"\r\nScreenshot file: ");sfappend(sfShotPath);}
 SetWindowTextW(sfReview,sfReport);
}
static void sfvalidate(void){
 W a[256],b[256],c[256];GetWindowTextW(sfTitle,a,COUNT(a));GetWindowTextW(sfDescription,b,COUNT(b));GetWindowTextW(sfEmail,c,COUNT(c));
 int at=0,dot=0;for(int i=0;c[i];i++){if(c[i]=='@')at=i;else if(c[i]=='.'&&at&&i>at+1&&c[i+1])dot=1;}
 sfValid=a[0]&&b[0]&&at>0&&dot;
 if(sfNavNext)EnableWindow(sfNavNext,sfStep==0?sfValid:sfStep==1?1:sfchecked(sfPrivacy)&&sfValid);
}
static void sfstage(int step){
 sfStep=step;sfhide();
 SetWindowTextW(sfNavBack,step?L"Back":L"Cancel");
 SetWindowTextW(sfNavNext,step==0?L"Next: System & Logs":step==1?L"Next: Review & Submit":L"Send Report");
 if(step==1)sfdiagnostics();if(step==2)sfbuild();
 sfvalidate();InvalidateRect(dialogwin,0,1);
}
static void supportdialog(void){
 H d=newdialog(4,L"Report a Problem",640,565);if(!d)return;
 sfShotImage=0;sfshotclear();sfStep=0;sfValid=0;memset(sfCounts,0,sizeof(sfCounts));
 sflabel(0,L"1  /  Issue Details",20,14,590);
 sflabel(0,L"Issue type",20,42,180);sfType=sfadd(0,L"COMBOBOX",L"",0x00210003,20,64,190,150,521);
 add(sfType,L"Bug");add(sfType,L"Feature request");add(sfType,L"Other");setsel(sfType,0);
 sflabel(0,L"Severity",226,42,170);sfSeverity=sfadd(0,L"COMBOBOX",L"",0x00210003,226,64,170,150,522);
 add(sfSeverity,L"Low");add(sfSeverity,L"Normal");add(sfSeverity,L"High");add(sfSeverity,L"Critical");setsel(sfSeverity,1);
 sflabel(0,L"Title *",20,96,600);sfTitle=sfedit(0,20,118,600,26,501,0);
 sflabel(0,L"Description *",20,150,600);sfDescription=sfedit(0,20,172,600,56,502,1);
 sflabel(0,L"Steps to reproduce",20,234,600);sfSteps=sfedit(0,20,256,600,55,503,1);
 sflabel(0,L"Expected result",20,317,290);sflabel(0,L"Actual result",326,317,290);
 sfExpected=sfedit(0,20,339,290,48,504,1);sfActual=sfedit(0,326,339,294,48,505,1);
 sflabel(0,L"Email *",20,394,290);sfEmail=sfedit(0,20,416,290,26,506,0);
 sflabel(0,L"GitHub username",326,394,140);sfGithub=sfedit(0,326,416,140,26,507,0);
 sflabel(0,L"Simtropolis username",476,394,144);sfSim=sfedit(0,476,416,144,26,508,0);
 sflabel(1,L"2  /  System & Logs",20,14,590);
 sfSystemCheck=sfadd(1,L"BUTTON",L"Include system diagnostics",0x10003,20,44,280,25,530);
 sfLogCheck=sfadd(1,L"BUTTON",L"Include recent application log",0x10003,310,44,310,25,531);
 SendMessageW(sfSystemCheck,0xf1,1,0);SendMessageW(sfLogCheck,0xf1,1,0);
 sflabel(1,L"Diagnostics preview",20,78,370);sfDiag=sfedit(1,20,100,370,320,532,1);SendMessageW(sfDiag,0xcf,1,0);
 sfShotCheck=sfadd(1,L"BUTTON",L"Include screenshot",0x10003,410,78,210,25,533);
 sfadd(1,L"BUTTON",L"Capture app",0x10000,410,112,100,30,534);
 sfadd(1,L"BUTTON",L"Browse",0x10000,518,112,100,30,535);
 sflabel(1,L"Screenshot preview",410,152,210);
 sflabel(1,L"Review attachments for personal information before continuing.",410,330,210);
 sflabel(2,L"3  /  Review & Submit",20,14,590);
 sflabel(2,L"Review your report and attachments before saving.",20,42,600);
 sfReview=sfedit(2,20,70,390,340,540,1);
 sflabel(2,L"Attachment preview",426,70,192);SendMessageW(sfReview,0xcf,1,0);
 sfPrivacy=sfadd(2,L"BUTTON",L"I have reviewed the report and consent to sharing its contents.",0x10003,20,420,600,26,541);
 sflabel(2,L"This preview saves locally. The reporting service is not connected.",20,450,600);
 sfNavBack=child(d,L"BUTTON",L"Cancel",0x10000,320,520,100,30,510);
 sfNavNext=child(d,L"BUTTON",L"Next: System & Logs",0x10001,430,520,190,30,511);
 sfstage(0);
}
static void sfdeliver(void){
 OPENFILE o={0};W path[1024];copy(path,L"SC4-Problem-Report.txt",COUNT(path));
 o.size=sizeof(o);o.owner=dialogwin;o.filter=L"Text report\0*.txt\0\0";o.file=path;o.maxFile=COUNT(path);o.defExt=L"txt";o.caption=L"Save local problem report";o.flags=0x2|0x800;
 extern int GetSaveFileNameW(OPENFILE*);if(!GetSaveFileNameW(&o))return;
 H f=CreateFileW(path,0x40000000,0,0,2,0x80,0);if(f==(H)(IP)-1){MessageBoxW(dialogwin,L"Could not save the report.",L"Report a Problem",0x30);return;}
 static char utf[96000];int n=WideCharToMultiByte(65001,0,sfReport,-1,utf,sizeof(utf),0,0);U wrote=0;
 int ok=n>0&&WriteFile(f,utf,n-1,&wrote,0);CloseHandle(f);
 if(!ok){MessageBoxW(dialogwin,L"Could not write the report.",L"Report a Problem",0x30);return;}
 MessageBoxW(dialogwin,L"Report saved locally. No data was sent. Include the screenshot separately if needed.",L"Report a Problem",0x40);
 sfshotclear();closedialog();status(L"Problem report saved locally.");
}
static void sfcommand(int id,int notify){
 if(id==510){if(sfStep)sfstage(sfStep-1);else {sfshotclear();closedialog();}return;}
 if(id==511){sfvalidate();if(sfStep==0&&sfValid)sfstage(1);else if(sfStep==1)sfstage(2);else if(sfStep==2&&sfchecked(sfPrivacy)&&sfValid)sfdeliver();return;}
 if(id==534){if(!sfcapture())MessageBoxW(dialogwin,L"Could not capture the application.",L"Screenshot",0x30);return;}
 if(id==535){
  OPENFILE o={0};W path[1024]={0};o.size=sizeof(o);o.owner=dialogwin;o.filter=L"Images\0*.png;*.jpg;*.jpeg;*.gif\0\0";o.file=path;o.maxFile=COUNT(path);o.flags=0x1800;
  if(GetOpenFileNameW(&o)){copy(sfShotPath,path,COUNT(sfShotPath));if(!sfshotload()){sfShotPath[0]=0;MessageBoxW(dialogwin,L"Could not open that image.",L"Screenshot",0x30);}}return;
 }
 if(id==531||id==530){sfdiagnostics();return;}
 if(id>=501&&id<=508||id==541)sfvalidate();
}
static void sfpaint(H dc){
 if((sfStep!=1&&sfStep!=2)||!sfShotImage)return;
 if(sfStep==2&&!sfchecked(sfShotCheck))return;
 int x=sfStep==1?410:426,y=sfStep==1?176:100,w=sfStep==1?206:190;
 H g=0;if(!GdipCreateFromHDC(dc,&g)){GdipDrawImageRectI(g,sfShotImage,x*dpi/96,y*dpi/96,w*dpi/96,(w*9/16)*dpi/96);GdipDeleteGraphics(g);}
}
