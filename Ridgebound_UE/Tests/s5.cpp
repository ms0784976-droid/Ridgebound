#include "S5Stream.h"
#include "TrialTests.h"
#include <stdio.h>
#include <stdlib.h>
int main(){
 const char* names[]={"Asterion","Vale","Roam","Brink","Drift","Cirque","Regent","Dune","Summit","Skarn","Larch","Timber","Cistern","Talus"};
 for(int k=0;k<rb::FleetCount;k++){
 rb::selectVehicle(k);
 char path[160]; snprintf(path,sizeof(path),"Content/S5Drive/%s.rbm",names[k]);
 printf("%s / ",names[k]);
 FILE* file=fopen(path,"rb");if(!file)return 1;
 fseek(file,0,SEEK_END);unsigned n=unsigned(ftell(file));rewind(file);
 auto* bytes=(unsigned char*)malloc(n);
 if(!bytes||fread(bytes,1,n,file)!=n)return 2;
 fclose(file);rb::S5Verify probe;
 if(!rb::S5Stream{bytes,n}.read(probe))return 3;
 if(rb::S5Stream{bytes,n-1}.read(probe))return 4;
 bytes[28+10]=99;
 if(rb::S5Stream{bytes,n}.read(probe))return 5;
 free(bytes);
 printf("stream validated; rejected truncated and misbound geometry\n");
 for(int m=0;m<4;m++){rb::setRegion(m);
 int values[]={rb::sceneTest(),rb::recoveryTest(),rb::driveTest(true),rb::driveTest(false)};
 for(int v:values){if(v){printf("Failure map %d at %d\n",m,v);return 6;}}
 }puts("4 regions / Native driving: both routes, winch, payout and saves PASS");}return 0;
}
