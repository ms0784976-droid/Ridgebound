template<class G> inline void trestle(G& g,float x){
 const float z=pass::level(x), waterZ=z-1.25f;
 g.layer=Stream;
 for(int sign:{-1,1})for(int j=0;j<18;j++){
  float y=sign*(4.f+j*4.f);
  float y0=sign<0?y-4:y;
  g.quad({x-14,y0,waterZ},{x+14,y0,waterZ},{x+14,y0+4,waterZ},{x-14,y0+4,waterZ},0x456f72);
 }
 g.layer=Deck;
 for(int i=0;i<80;i++){
  float px=x-12+(i+.5f)*.3f;
  unsigned tone=(hash(i+int(x))&1)?0x856144:0x765139;
  g.box(px,0,z-.083f,.296f,5.82f,.2f,tone);
  for(int side:{-1,1})g.box(px,2.14f*side,z+.021f,.05f,.05f,.008f,0x423735);
 }
 g.layer=Wood;
 for(int side:{-1,1}){
  float y=side*2.65f;
  g.box(x,y,z-.33f,24,.35f,.54f,0x483022);
  for(int i=-4;i<=4;i++){
   g.box(x+3*i,y,z-.49f,.23f,.25f,3.2f,0x765139);
   g.box(x+3*i,y,z+1.09f,.27f,.28f,.08f,0xd9a750);
   if(i<4)g.rod(x+3*i,y,z-.95f,x+3*i+3,y,z-.15f,.11f,0x62412b,6);
  }
  for(float h:{.33f,.92f})g.box(x,y,z+h,24.2f,.19f,.18f,0x835840);
 }
 g.layer=-1;
}
