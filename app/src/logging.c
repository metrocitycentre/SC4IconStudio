typedef struct {unsigned short year,month,dayofweek,day,hour,minute,second,millis;} ST;
typedef struct {U lo,hi;} FT;
extern void GetLocalTime(ST*),GetSystemTimeAsFileTime(FT*);
extern int FileTimeToSystemTime(const FT*,ST*);
extern U GetFileSize(H,U*);
extern U SetFilePointer(H,IP,int*,U);
static int logEnabled=1;
static W logpath[1024];
static void digits(char*p,int n,int width){while(width){p[--width]=(char)('0'+n%10);n/=10;}}
static void datestamp(char*p,const ST*t){digits(p,t->year,4);p[4]='-';digits(p+5,t->month,2);p[7]='-';digits(p+8,t->day,2);}
static void prunelog(void);
static int lastPruneDay;
static void logline(const char*s){
 if(!logEnabled)return;
 ST t;GetLocalTime(&t);
 int day=t.year*10000+t.month*100+t.day;
 if(lastPruneDay&&day!=lastPruneDay)prunelog();
 lastPruneDay=day;char line[768];datestamp(line,&t);line[10]=' ';digits(line+11,t.hour,2);line[13]=':';digits(line+14,t.minute,2);line[16]=':';digits(line+17,t.second,2);line[19]=' ';int n=20;
 while(*s&&n<765)line[n++]=*s++;line[n++]='\r';line[n++]='\n';
 H f=CreateFileW(logpath,4,3,0,4,0x80,0);
 if(f!=(H)(IP)-1){U wrote;WriteFile(f,line,n,&wrote,0);CloseHandle(f);}
}
static void logcode(const char*label,U value){
 char b[128],rev[16];int n=0,k=0;while(*label&&n<108)b[n++]=*label++;
 do{rev[k++]=(char)('0'+value%10);value/=10;}while(value&&k<16);
 while(k)b[n++]=rev[--k];b[n]=0;logline(b);
}
/* Keep records from the last 30 days. A bounded read also limits startup work. */
static unsigned char logbuf[4194304];
static void prunelog(void){
 H f=CreateFileW(logpath,0x80000000u,3,0,3,0x80,0);if(f==(H)(IP)-1)return;
 U size=GetFileSize(f,0),got=0;int capped=0;
 if(size==(U)-1){CloseHandle(f);return;}
 if(size>sizeof(logbuf)){SetFilePointer(f,(IP)(size-sizeof(logbuf)),0,0);size=sizeof(logbuf);capped=1;}
 if(!ReadFile(f,logbuf,size,&got,0)){CloseHandle(f);return;}CloseHandle(f);
 FT ft;ST cutoff;GetSystemTimeAsFileTime(&ft);UP ticks=((UP)ft.hi<<32)|ft.lo;ticks-=25920000000000ULL;ft.lo=(U)ticks;ft.hi=(U)(ticks>>32);
 if(!FileTimeToSystemTime(&ft,&cutoff))return;
 char date[10];datestamp(date,&cutoff);U dst=0;
 U first=0;if(capped){while(first<got&&logbuf[first]!='\n')first++;if(first<got)first++;}
 for(U i=first;i<got;){U start=i;while(i<got&&logbuf[i]!='\n')i++;if(i<got)i++;
  int keep=1;if(i-start>=10){for(int j=0;j<10;j++){if(logbuf[start+j]!=date[j]){keep=logbuf[start+j]>date[j];break;}}}
  if(keep){for(U j=start;j<i;j++)logbuf[dst++]=logbuf[j];}
 }
 if(dst==got&&!capped)return;
 f=CreateFileW(logpath,0x40000000,1,0,2,0x80,0);if(f!=(H)(IP)-1){U n;WriteFile(f,logbuf,dst,&n,0);CloseHandle(f);}
}
