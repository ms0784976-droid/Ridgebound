#include <initializer_list>
#include <cstdio>
#include "TrialTests.h"
int main(){
 for(int i:{0,8,10}){
  rb::selectVehicle(i);
  printf("%d rescue=%d main=%d bypass=%d\n",i,rb::recoveryTest(),rb::driveTest(false),rb::driveTest(true));
 }
}
