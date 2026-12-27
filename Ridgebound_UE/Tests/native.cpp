#include "TrialTests.h"
#include <stdio.h>
int main(){
 int codes[]={rb::sceneTest(),rb::recoveryTest(),rb::driveTest(true),rb::driveTest(false)};
 const char* names[]={"meshes + terrain","winch + save","high route","river ford"};
 int rc=0;
 for(int i=0;i<4;i++){
  printf("Native %s: %s",names[i],codes[i]?"FAIL":"PASS");
  if(codes[i]){printf(" (TrialTests.h line %d)",codes[i]);rc=1;}
  printf("\n");
 }
 return rc;
}
