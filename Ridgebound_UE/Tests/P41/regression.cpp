#include <initializer_list>
#include <cstdio>
#include "TrialTests.h"
#include <cstdio>
int main(){
 int bad=0;
 puts("vehicle,region,scene,rescue,high,ford");
 for(int i=0;i<rb::FleetCount;i++){
  rb::selectVehicle(i);
  for(int j=0;j<4;j++){
   rb::setRegion(j);
   int scene=rb::sceneTest(),rescue=rb::recoveryTest(),safe=rb::driveTest(true),wet=rb::driveTest(false);
   printf("%d,%d,%d,%d,%d,%d\n",i,j,scene,rescue,safe,wet);
   bad+=scene||rescue||safe||wet;
  }
 }
 return bad?1:0;
}
