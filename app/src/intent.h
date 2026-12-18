/* Subject-specific vector recipes for common ambiguous prompts. Recipes are
   composed on the same 100-unit grid as Ollama drawings. */
#include "semantic.h"
static const char *extraDrawing[]={
 /* Pool triangle */
 "P 50 15 87 77 13 77; P 50 24 77 71 23 71; P 50 30 70 67 30 67; H 50 40 6; H 43 51 6; H 57 51 6; H 36 62 6; H 50 62 6; H 64 62 6; P 50 22 77 70 72 70 50 29",
 /* Skyscraper */
 "P 27 83 27 35 36 35 36 22 47 22 47 12 52 12 52 22 64 22 64 35 73 35 73 83; Q 34 42 7 11; Q 47 42 7 11; Q 60 42 7 11; Q 34 59 7 11; Q 47 59 7 11; Q 60 59 7 11; R 22 83 56 4",
 /* Bank tower */
 "R 31 29 38 54; P 27 29 50 13 73 29; Q 37 36 7 11; Q 49 36 7 11; Q 59 36 6 11; Q 37 52 7 11; Q 49 52 7 11; Q 59 52 6 11; R 21 72 58 12; P 18 72 36 60 54 72; Q 29 74 5 8; Q 39 74 5 8; R 18 84 64 4",
 /* Water treatment tank */
 "E 36 60 20 10; R 16 45 40 15; E 36 45 20 10; O 36 45 14 5; E 68 69 18 9; R 50 57 36 12; E 68 57 18 9; O 68 57 12 4; L 39 38 39 23 4; L 39 23 61 23 4; L 61 23 61 43 4",
 /* Race circuit alternative */
 "E 49 52 40 27; O 49 52 29 17; L 66 71 74 62 4; R 69 52 10 13; Q 69 55 5 3; Q 74 58 5 3; Q 69 61 5 3"
};
typedef struct {const char *phrase;int a,b,c;} IntentRule;
/* Negative indices refer to extraDrawing[-1-index]. */
static const IntentRule intentRules[]={
 {"pool table",1,2,-1},{"billiard table",1,2,-1},{"billiards table",1,2,-1},
 {"pool cue",2,0,-1},{"billiard cue",2,0,-1},{"snooker cue",2,0,-1},
 {"pool hall",0,1,2},{"pool billiards",0,1,2},{"billiards",0,1,2},{"billiard",0,1,2},
 {"snooker",0,1,2},{"eight ball",0,2,1},{"8 ball",0,2,1},
 {"swimming pool",3,3,3},{"swim pool",3,3,3},{"water treatment", -4,-4,-4},{"wastewater", -4,-4,-4},
 {"horse racetrack",5,5,5},{"horse race track",5,5,5},{"horse racing",5,5,5},{"racecourse",5,5,5},
 {"racetrack",4,-5,4},{"race track",4,-5,4},{"motor racing",4,-5,4},
 {"toronto city hall",6,6,6},{"cn tower",7,7,7},{"eiffel tower",8,8,8},
 {"big ben",9,9,9},{"space needle",10,10,10},{"empire state building",11,11,11},{"tower bridge",12,12,12},
 {"bank tower",-3,-3,-3},{"skyscraper",-2,-2,-2}
};
static int intentword(int c){return (c>='a'&&c<='z')||(c>='0'&&c<='9');}
static int intentmatch(const char *text,const char *phrase){
 for(int i=0;text[i];i++){
  if(i&&intentword(text[i-1]))continue;
  int j=0;while(phrase[j]&&text[i+j]==phrase[j])j++;
  if(!phrase[j]&&!intentword(text[i+j]))return 1;
 }return 0;
}
/* Normalize punctuation and case. A longer specific phrase wins. */
static int resolveintent(const char *input,const char *context,unsigned seed){
 char text[160];int n=0,space=1;
 for(int i=0;input[i]&&n<159;i++){
  int c=(unsigned char)input[i];if(c>='A'&&c<='Z')c+=32;
  if(intentword(c)){text[n++]=(char)c;space=0;}
  else if(!space){text[n++]=' ';space=1;}
 }if(n&&text[n-1]==' ')n--;text[n]=0;
 int best=-1,score=0;
 for(int i=0;i<(int)(sizeof(intentRules)/sizeof(intentRules[0]));i++){
  int l=0;while(intentRules[i].phrase[l])l++;
  if(l>score&&intentmatch(text,intentRules[i].phrase)){score=l;best=i;}
 }
 /* An unqualified pool follows the selected menu. */
 if(best<0&&intentmatch(text,"pool")){
  if(intentmatch(context,"Water")||intentmatch(context,"Parks"))return 3;
  return (int)(seed%3);
 }
 if(best<0)return 999;
 const IntentRule*r=&intentRules[best];return seed%3==0?r->a:seed%3==1?r->b:r->c;
}
static const char *intentdrawing(int id){
 if(id>=0&&id<(int)(sizeof(semanticDrawing)/sizeof(semanticDrawing[0])))return semanticDrawing[id];
 if(id<0&&-1-id<(int)(sizeof(extraDrawing)/sizeof(extraDrawing[0])))return extraDrawing[-1-id];
 return 0;
}
