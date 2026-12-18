extern int GdipDisposeImage(H);
/* Support reports stay local until the user reviews and submits them on GitHub. */
extern int OpenClipboard(H),EmptyClipboard(void),CloseClipboard(void);
extern H GlobalAlloc(U,UP),GlobalLock(H),GlobalFree(H),SetClipboardData(U,H);
extern int GlobalUnlock(H);
extern H GetWindowDC(H),CreateCompatibleDC(H),CreateCompatibleBitmap(H,int,int),SelectObject(H,H);
extern int ReleaseDC(H,H),DeleteDC(H),PrintWindow(H,H,U),GetWindowRect(H,RECT*),BitBlt(H,int,int,int,int,H,int,int,U);
extern int GdipCreateBitmapFromHBITMAP(H,H,H*),GdipSaveImageToFile(H,const W*,const GUID*,void*);
static H sfTitle,sfName,sfEmail,sfGithub,sfSim,sfDetails,sfLog,sfSystem,sfShot,sfReview;
static H sfFields[24],sfReviewLabel;static int sfN,sfStep;
static W sfReport[24000],sfScreenshot[1024],sfIssueTitle[160];
#include "github-issues.c"
static void sfadd(H c){if(sfN<24)sfFields[sfN++]=c;}
static H sfchild(H d,const W*cls,const W*t,U style,int x,int y,int w,int h,int id){
 H c=child(d,cls,t,style,x,y,w,h,id);sfadd(c);return c;
}
static int sfchecked(H c){return SendMessageW(c,0xf0,0,0)==1;}
static int sfcapture(void){
 RECT r;if(!GetWindowRect(mainwin,&r))return 0;
 int w=r.r-r.l,h=r.b-r.t;if(w<1||h<1||w>8000||h>8000)return 0;
 H dc=GetWindowDC(mainwin),mem=dc?CreateCompatibleDC(dc):0;
 H bmp=mem?CreateCompatibleBitmap(dc,w,h):0,old=bmp?SelectObject(mem,bmp):0,img=0;int ok=0;
 if(bmp){
  int drawn=PrintWindow(mainwin,mem,2);
  if(!drawn)drawn=BitBlt(mem,0,0,w,h,dc,0,0,0x00cc0020);
  if(drawn&&!GdipCreateBitmapFromHBITMAP(bmp,0,&img)){
   GUID png={0x557cf406,0x1a04,0x11d3,{0x9a,0x73,0,0,0xf8,0x1e,0xf3,0x2e}};
   ST t;GetLocalTime(&t);char a[24];datestamp(a,&t);a[10]='-';digits(a+11,t.hour,2);digits(a+13,t.minute,2);digits(a+15,t.second,2);a[17]=0;
   copy(sfScreenshot,exe,1024);int n=len(sfScreenshot);while(n&&sfScreenshot[n-1]!='\\'&&sfScreenshot[n-1]!='/')n--;sfScreenshot[n]=0;
   W stamp[24];ascii(stamp,a,24);cat(sfScreenshot,L"SC4-Support-",1024);cat(sfScreenshot,stamp,1024);cat(sfScreenshot,L".png",1024);
   ok=!GdipSaveImageToFile(img,sfScreenshot,&png,0);GdipDisposeImage(img);
  }
  SelectObject(mem,old);DeleteObject(bmp);
 }
 if(mem)DeleteDC(mem);if(dc)ReleaseDC(mainwin,dc);
 if(!ok)sfScreenshot[0]=0;return ok;
}
static void sfappend(const W*s){cat(sfReport,s,COUNT(sfReport));}
static void sffield(const W*label,H c){
 W b[2048];GetWindowTextW(c,b,COUNT(b));sfappend(label);sfappend(b[0]?b:L"(not provided)");sfappend(L"\r\n");
}
typedef struct {U size,major,minor,build,platform;W csd[128];} SFVERSION;
extern H GetProcAddress(H,const char*);
static void sfbuild(void){
 sfReport[0]=0;GetWindowTextW(sfTitle,sfIssueTitle,COUNT(sfIssueTitle));
 sfappend(L"## Problem\r\n");sffield(L"Title: ",sfTitle);sffield(L"Details and steps: ",sfDetails);
 sfappend(L"\r\n## Reporter\r\n");sffield(L"Display name: ",sfName);sffield(L"GitHub: ",sfGithub);sffield(L"Simtropolis: ",sfSim);
 ST t;GetLocalTime(&t);char a[32];datestamp(a,&t);a[10]=' ';digits(a+11,t.hour,2);a[13]=':';digits(a+14,t.minute,2);a[16]=0;
 W wt[32];ascii(wt,a,32);sfappend(L"\r\n## Environment\r\nReported locally: ");sfappend(wt);sfappend(L"\r\nSC4 Icon Studio 0.2.2\r\n");
 if(sfchecked(sfSystem)){
  sfappend(L"Ollama: ");sfappend(ollamaVersion);sfappend(L"\r\nBuild target: Windows x64\r\n");
  typedef int (*VERSIONFN)(SFVERSION*);
  VERSIONFN version=(VERSIONFN)GetProcAddress(GetModuleHandleW(L"ntdll.dll"),"RtlGetVersion");
  SFVERSION v={0};v.size=sizeof(v);
  if(version&&version(&v)==0){sfappend(L"Windows build: ");W num[32]={0};addnum(num,v.build,32);sfappend(num);sfappend(L"\r\n");}
  sfappend(L"Recent status: ");sfappend(statusText);sfappend(L"\r\n");
  sfappend(L"\r\n## Recent actions\r\n");for(int i=0;i<actionCount;i++){sfappend(L"- ");sfappend(actionHistory[i]);sfappend(L"\r\n");}
 }
 if(sfchecked(sfLog)){
  sfappend(L"\r\n## Recent application log\r\n");
  H f=CreateFileW(logpath,0x80000000u,3,0,3,0x80,0);
  if(f!=(H)(IP)-1){
   static char raw[8193];U size=GetFileSize(f,0),got=0;
   if(size>8192){SetFilePointer(f,(IP)(size-8192),0,0);size=8192;}
   if(ReadFile(f,raw,size,&got,0)){raw[got]=0;W w[8193];ascii(w,raw,8193);sfappend(w);}
   CloseHandle(f);
  }else sfappend(L"Log unavailable.\r\n");
 }
 if(sfScreenshot[0])sfappend(L"\r\nScreenshot saved locally. Attach it in GitHub if appropriate.\r\n");
}
static int sfclipboard(const W*s){
 if(!OpenClipboard(dialogwin))return 0;
 H m=GlobalAlloc(0x42,(len(s)+1)*2);W*p=m?GlobalLock(m):0;
 if(!p){if(m)GlobalFree(m);CloseClipboard();return 0;}
 copy(p,s,len(s)+1);GlobalUnlock(m);EmptyClipboard();
 int ok=SetClipboardData(13,m)!=0;if(!ok)GlobalFree(m);CloseClipboard();return ok;
}
static void supportdialog(void){
 H d=newdialog(4,L"Submit a Problem",590,472);if(!d)return;
 sfN=sfStep=0;sfScreenshot[0]=0;
 sfchild(d,L"STATIC",L"Tell us what happened",0,20,14,540,24,0);
 sfchild(d,L"STATIC",L"Problem title",0,20,45,260,20,0);
 sfTitle=sfchild(d,L"EDIT",L"",0x00810080,20,66,550,26,501);
 sfchild(d,L"STATIC",L"Steps to reproduce, expected and actual results",0,20,98,550,20,0);
 sfDetails=sfchild(d,L"EDIT",L"",0x00810044|0x00200000,20,119,550,94,502);
 sfchild(d,L"STATIC",L"Display name",0,20,222,170,20,0);
 sfchild(d,L"STATIC",L"GitHub username",0,205,222,170,20,0);
 sfchild(d,L"STATIC",L"Simtropolis username",0,390,222,180,20,0);
 sfName=sfchild(d,L"EDIT",L"",0x00810080,20,242,170,26,503);
 sfGithub=sfchild(d,L"EDIT",L"",0x00810080,205,242,170,26,504);
 sfSim=sfchild(d,L"EDIT",L"",0x00810080,390,242,180,26,505);
 sfSystem=sfchild(d,L"BUTTON",L"Include system details",0x10003,20,281,250,24,506);
 sfLog=sfchild(d,L"BUTTON",L"Include recent log",0x10003,290,281,260,24,507);
 SendMessageW(sfSystem,0xf1,1,0);
 sfShot=sfchild(d,L"BUTTON",L"Capture app screenshot",0x10003,20,311,300,24,508);
 sfchild(d,L"STATIC",L"Review all details before posting. GitHub issues may be public.",0,20,343,550,36,0);
 child(d,L"BUTTON",L"Cancel",0x10000,370,427,90,30,510);
 child(d,L"BUTTON",L"Review",0x10001,470,427,100,30,511);
}
static void sfreview(void){
 W t[160];GetWindowTextW(sfTitle,t,160);if(!t[0]){MessageBoxW(dialogwin,L"Enter a problem title first.",L"Submit a Problem",0x30);return;}
 if(sfchecked(sfShot)&&!sfcapture())MessageBoxW(dialogwin,L"Screenshot capture failed. You can attach one manually on GitHub.",L"Screenshot",0x30);
 sfbuild();
 for(int i=0;i<sfN;i++)ShowWindow(sfFields[i],0);
 sfReview=child(dialogwin,L"EDIT",sfReport,0x00810044|0x00200000,20,48,550,294,512);
 SetWindowTextW(sfReview,sfReport);
 sfReviewLabel=child(dialogwin,L"STATIC",L"Review the report before submitting to GitHub.",0,20,20,550,24,0);
 sfTokenLabel=child(dialogwin,L"STATIC",L"GitHub token (Issues write, kept in memory only)",0,20,348,550,20,0);
 sfToken=child(dialogwin,L"EDIT",L"",0x00810080|0x20,20,370,550,26,514);
 SendMessageW(sfToken,0xc5,511,0);
 sfBrowser=child(dialogwin,L"BUTTON",L"Open in browser",0x10000,208,427,150,30,513);
 sfStep=1;SetWindowTextW(dialogwin,L"Review Problem Report");
 /* Original navigation remains in place. */
 extern H GetDlgItem(H,int);
 SetWindowTextW(GetDlgItem(dialogwin,510),L"Back");SetWindowTextW(GetDlgItem(dialogwin,511),L"Submit");
}
static void sfback(void){
 ShowWindow(sfReview,0);ShowWindow(sfReviewLabel,0);
 SetWindowTextW(sfToken,L"");ShowWindow(sfToken,0);ShowWindow(sfTokenLabel,0);ShowWindow(sfBrowser,0);
 for(int i=0;i<sfN;i++)ShowWindow(sfFields[i],5);
 extern H GetDlgItem(H,int);
 SetWindowTextW(GetDlgItem(dialogwin,510),L"Cancel");SetWindowTextW(GetDlgItem(dialogwin,511),L"Review");
 SetWindowTextW(dialogwin,L"Submit a Problem");sfStep=0;
}
static void sfcommand(int id){
 if(sfSending)return;
 if(id==510){if(sfStep)sfback();else closedialog();return;}
 if(id!=511)return;
 if(!sfStep){sfreview();return;}
 sfsubmit();
}
static void sfbrowser(void){
 static W edited[24000];GetWindowTextW(sfReview,edited,COUNT(edited));
 if(!sfclipboard(edited)){MessageBoxW(dialogwin,L"Could not copy the report. Select and copy the text manually.",L"Support",0x30);return;}
 H result=ShellExecuteW(dialogwin,L"open",L"https://github.com/metrocitycentre/SC4IconStudio/issues/new",0,0,1);
 if((UP)result<=32){MessageBoxW(dialogwin,L"Could not open the browser. Your report is on the clipboard.",L"Support",0x30);return;}
 logline("Support report copied and GitHub issue form opened");
 MessageBoxW(dialogwin,sfScreenshot[0]?L"Report copied. Paste it into the GitHub issue, attach the saved screenshot from the app folder, then submit.":L"Report copied. Paste it into the GitHub issue, then submit while signed in.",L"GitHub support",0x40);
 closedialog();status(L"Support report copied to clipboard.");
}
