#pragma once

// Summit K4. Dimensions in metres, origin on the ground halfway between axles.
// +X forward, +Y passenger side, +Z up. Colour arguments are sRGB, 0xRRGGBB.
// Emit independent rigid parts so the suspension, wheels and freight can move
// without rebuilding any geometry. Neither host needs a model importer.
namespace rb
{
template<class G> void MakeK4(G& g, int part)
{
    g.layer=-2;
    constexpr int Paint = 0xD78923;
    constexpr int Sun = 0xF0A83F;
    constexpr int Ochre = 0xAB601C;
    constexpr int Shadow = 0x693D20;
    constexpr int Seal = 0x121B1D;
    constexpr int Tire = 0x242526;
    constexpr int Steel = 0x333C3D;
    constexpr int Edge = 0x58605D;
    constexpr int Alloy = 0xA8A9A0;
    constexpr int Glass = 0x20363E;
    constexpr int Sky = 0x3B545D;
    constexpr int Reflector = 0xFFA11F;
    constexpr int Rescue = 0xF07428;

    // A symmetric wheel on a transverse spindle. Radius including lugs 430 mm.
    // The bolt ring and V tread make rotation readable even at crawling speed.
    if (part == 1)
    {
        auto ring = [&](float half, float radius, int color, int sides)
        {
            g.rod(0,-half,0, 0,half,0, radius,color,sides);
        };
        // Sidewall rolls off the tread on both sides of the rim.
        for(int j=0;j<48;++j){
            float a=j*7.5f*deg,b=(j+1)*7.5f*deg;
            auto at=[](float t,float y,float r){return Vec{cosr(t)*r,y,sinr(t)*r};};
            const float sections[]={-.168f,-.161f,-.143f,-.124f,.124f,.143f,.161f,.168f};
            const float radii[]={.335f,.365f,.387f,.398f,.398f,.387f,.365f,.335f};
            for(int n=0;n<7;n++)
                g.quad(at(a,sections[n],radii[n]),at(a,sections[n+1],radii[n+1]),at(b,sections[n+1],radii[n+1]),at(b,sections[n],radii[n]),Tire);
            if(j%2==0)g.rod(.213f*cosr(a),-.191f,.213f*sinr(a),.213f*cosr(a),.191f,.213f*sinr(a),.009f,Alloy,6);
        }
        ring(.148f,.33f,Tire,48);
        ring(.168f,.356f,0x30302D,24);
        ring(.172f,.325f,Tire,24);
        ring(.176f,.254f,Seal,24);
        ring(.180f,.236f,0x77766A,24);
        ring(.183f,.214f,Steel,24);
        ring(.186f,.187f,Seal,24);
        for (int i=0; i<4; ++i)
            g.box(0,0,0, .406f,.382f,.054f, Edge,0,45.f*float(i));
        ring(.196f,.099f,Steel,12);
        ring(.202f,.055f,0x73736A,8);
        ring(.206f,.034f,Seal,8);
        // Unit circle generated at 15 degree intervals without a runtime math library.
        float x=1, z=0;
        for (int i=0; i<24; ++i)
        {
            float angle=15.f*float(i);
            const int tread = i%3 ? 0x393631 : 0x4C4235;
            g.box(.404f*x,-.082f,.404f*z, .041f,.165f,.082f,tread,0,angle, 15);
            g.box(.404f*x, .082f,.404f*z, .041f,.165f,.082f,tread,0,angle,-15);
            if (i%2 == 0)
                g.box(.368f*x,0,.368f*z, .058f,.348f,.056f,Tire,0,angle);
            if (i%3 == 0)
                g.rod(.076f*x,-.202f,.076f*z, .076f*x,.202f,.076f*z,.012f,Alloy,6);
            const float nextX=.965925826f*x-.258819045f*z;
            z=.258819045f*x+.965925826f*z;
            x=nextX;
        }
        return;
    }

    // Two weatherproof cases held to the rack by tensioned webbing. Both
    // cases belong to the single 350 kg pine-supply consignment.
    if (part == 2)
    {
        for (int i=0; i<2; ++i)
        {
            const float x=i ? -.28f : -1.34f;
            const float h=i ? .30f : .36f;
            const float top=2.18f+h;
            const float mid=2.16f+.5f*h;
            g.panel(x,0,mid, .99f,1.44f,h,i ? 0x5B6956 : 0x8D774C);
            g.panel(x,0,top-.023f, 1.02f,1.47f,.045f,i ? 0x84927A : 0xAC9362);
            g.box(x,0,top-.058f, 1.01f,1.465f,.026f,Seal);
            for (int j=-1; j<=1; j+=2)
            {
                const float s=float(j);
                g.box(x,.494f*s,top+.008f,1.03f,.061f,.016f,Rescue);
                for (int k=-1; k<=1; k+=2)
                {
                    const float end=x+.509f*float(k);
                    g.box(end,.494f*s,mid,.022f,.061f,h+.056f,Rescue);
                    g.box(end,.704f*s,mid,.032f,.065f,h+.028f,Steel);
                    g.box(end,.494f*s,mid+.03f,.039f,.086f,.077f,Edge);
                }
                g.box(x,.738f*s,mid+.01f,.245f,.032f,.076f,Steel);
            }
            g.box(x-.503f,0,mid+.02f,.023f,.30f,.097f,0xD7C898);
            g.box(x-.517f,0,mid+.012f,.012f,.147f,.031f,Shadow);
        }
        return;
    }
    if (part != 0) return;

    // Ladder frame, transfer case and live axles. The differential housing
    // clears a level surface by 310 mm. Leave space for suspension travel.
    g.box(0,0,.76f,4.31f,1.33f,.435f,Seal);
    g.box(.06f,0,.46f,1.56f,.63f,.157f,Steel);
    g.rod(-1.43f,0,.43f, 1.43f,0,.43f, .053f,Edge);
    for (int i=-1; i<=1; i+=2)
    {
        const float s=float(i);
        g.box(0,.49f*s,.535f,4.38f,.124f,.157f,Steel);
        g.rod(1.43f*s,-.87f,.43f, 1.43f*s,.87f,.43f, .071f,Steel);
        g.rod(1.43f*s,-.15f,.43f, 1.43f*s,.15f,.43f, .120f,Steel);
        for (int j=-1; j<=1; j+=2)
        {
            const float y=.646f*float(j);
            g.rod(1.43f*s,y,.43f, 1.24f*s,.85f*y,.82f, .042f,Reflector);
            g.rod(1.43f*s,y,.43f, .78f*s,y,.53f, .034f,Edge);
        }
    }

    // High belt line, stepped bonnet and blacked-out glasshouse.
    g.panel(-.015f,0,1.104f,4.39f,1.848f,.304f,Paint);
    g.box(-.035f,0,.794f,1.71f,1.866f,.446f,Ochre);
    g.panel(-.039f,0,.912f,1.696f,1.877f,.517f,Paint);
    g.box(-.05f,0,.603f,1.77f,1.894f,.084f,Shadow);
    g.panel(-.709f,0,1.269f,3.00f,1.834f,.099f,Sun);
    g.panel(1.46f,0,1.268f,1.446f,1.785f,.093f,Sun);
    g.panel(1.40f,0,1.335f,1.48f,1.169f,.084f,Paint);
    g.box(1.76f,0,1.399f,.451f,.75f,.072f,Ochre,0,-5);
    g.box(1.981f,0,1.378f,.023f,.673f,.05f,Seal);
    g.panel(-.826f,0,1.606f,2.68f,1.75f,.634f,Paint);
    g.panel(-.871f,0,1.948f,2.702f,1.825f,.082f,Sun);
    g.panel(-.866f,0,1.985f,2.744f,1.858f,.036f,Ochre);
    g.panel(-.86f,0,2.013f,2.636f,1.748f,.055f,Paint);
    g.box(.584f,0,1.601f,.227f,1.743f,.661f,Paint,0,23);
    g.box(.695f,0,1.619f,.042f,1.685f,.646f,Seal,0,23);
    g.box(.716f,0,1.627f,.021f,1.604f,.576f,Glass,0,23);
    g.box(.631f,0,1.847f,.021f,1.601f,.083f,Sky,0,23);

    // Door panels, glazing, protective steps, mirrors and wheel flares.
    for (int i=-1; i<=1; i+=2)
    {
        const float s=float(i);
        auto pane = [&](float x,float length)
        {
            g.box(x,.881f*s,1.613f,length,.024f,.573f,Seal);
            g.box(x,.895f*s,1.618f,length-.051f,.012f,.502f,Glass);
            g.box(x,.903f*s,1.836f,length-.051f,.007f,.066f,Sky);
        };
        pane(.130f,.695f);
        pane(-.677f,.758f);
        pane(-1.632f,.956f);
        g.box(-.861f,.904f*s,1.617f,.024f,.01f,.516f,Seal);
        g.box(-.848f,.930f*s,1.218f,2.696f,.018f,.022f,Ochre);
        g.box(-.17f,.944f*s,.932f,.018f,.017f,.63f,Shadow);
        g.box(.76f,.944f*s,.938f,.015f,.017f,.617f,Shadow);
        g.box(-.847f,.944f*s,.935f,.015f,.017f,.617f,Shadow);
        for (int j=0; j<2; ++j)
        {
            const float x=-.702f+float(j)*.692f;
            g.box(x,.953f*s,1.118f,.166f,.045f,.047f,Seal);
            g.box(x+.717f,.951f*s,.812f,.072f,.031f,.101f,Ochre);
        }
        g.rod(.68f,.901f*s,1.322f, .603f,1.111f*s,1.508f, .024f,Seal);
        g.box(.61f,1.098f*s,1.546f,.113f,.162f,.224f,Steel);
        g.box(.551f,1.098f*s,1.546f,.014f,.144f,.184f,0x76929B);
        g.rod(.846f,.143f*s,1.352f, .83f,.693f*s,1.40f, .011f,Seal);
        g.box(-.032f,.921f*s,.514f,1.706f,.195f,.055f,Steel);
        g.rod(-.879f,1.004f*s,.526f, .806f,1.004f*s,.526f, .039f,Edge);
        for (int a=-1; a<=1; a+=2)
        {
            const float x=1.43f*float(a);
            g.box(x,.917f*s,.991f,.815f,.355f,.106f,Steel);
            g.box(x,1.094f*s,1.02f,.791f,.015f,.032f,Edge);
            for (int e=-1; e<=1; e+=2)
            {
                const float d=float(e);
                g.box(x+.491f*d,.923f*s,.845f,.412f,.337f,.107f,Steel,0,-60.f*d);
                g.box(x+.399f*d,1.102f*s,.989f,.026f,.012f,.026f,Alloy);
            }
            g.box(x-.569f,.91f*s,.56f,.047f,.311f,.491f,Tire,0,7);
        }
        g.box(2.065f,.83f*s,.861f,.258f,.203f,.297f,Ochre);
        g.box(-2.090f,.833f*s,.824f,.24f,.182f,.367f,Ochre);
        g.box(1.936f,.934f*s,1.14f,.15f,.036f,.069f,Reflector);
    }
    // Raised intake with a forward-facing dust cap.
    g.rod(.908f,-.933f,1.192f,.538f,-.925f,2.047f,.057f,Steel);
    g.box(.572f,-.925f,2.061f,.178f,.151f,.129f,Seal);
    g.box(.665f,-.925f,2.061f,.015f,.126f,.084f,Edge);

    // Split grille, round lamps, recovery points and armoured sump.
    g.box(2.19f,0,1.076f,.045f,1.798f,.354f,Seal);
    g.box(2.224f,0,1.076f,.042f,.048f,.356f,Paint);
    g.box(2.110f,0,.591f,.537f,1.30f,.095f,Edge,0,26);
    g.panel(2.24f,0,.739f,.241f,2.007f,.188f,Steel);
    for (int i=-1; i<=1; i+=2)
    {
        const float s=float(i);
        for (int bar=0; bar<4; ++bar)
            g.box(2.222f,.25f*s,.953f+.079f*float(bar),.027f,.441f,.015f,Edge);
        g.rod(2.208f,.63f*s,1.08f, 2.237f,.63f*s,1.08f,.166f,Edge,16);
        g.rod(2.224f,.63f*s,1.08f, 2.245f,.63f*s,1.08f,.136f,0xFBC871,16);
        g.rod(2.244f,.63f*s,1.08f, 2.251f,.63f*s,1.08f,.108f,0xFFF8D4,16);
        g.box(2.219f,.838f*s,1.174f,.039f,.096f,.059f,Reflector);
        g.box(2.39f,.641f*s,.714f,.094f,.128f,.161f,Edge);
        g.box(2.415f,.641f*s,.633f,.039f,.088f,.118f,Rescue);
        g.box(2.393f,.259f*s,.742f,.132f,.057f,.302f,Seal);
    }
    g.rod(2.38f,-.251f,.754f,2.38f,.251f,.754f,.072f,Alloy,12);
    g.box(2.426f,0,.628f,.077f,.477f,.111f,Edge);
    g.box(2.469f,0,.620f,.013f,.359f,.046f,Seal);

    for(int i=-1;i<=1;i+=2){
        float y=i*.63f;
        // Concentric lamp bezel, optical ridges and steel brush guard.
        for(int b=-2;b<=2;b++)
            g.rod(2.252f,y+.035f*b,1.016f,2.252f,y+.035f*b,1.146f,.004f,0xFBC871,6);
        g.rod(2.353f,i*.87f,.78f,2.30f,i*.86f,1.292f,.029f,Steel,14);
        g.rod(2.30f,i*.86f,1.292f,2.30f,i*.48f,1.292f,.029f,Steel,14);
        for(int j=0;j<9;j++)g.box(2.218f,i*(.064f+j*.047f),1.069f,.009f,.011f,.30f,Steel);
        g.rod(-.89f,i*.94f,.546f,.83f,i*.94f,.546f,.039f,Alloy,12);
        for(int j=0;j<11;j++)g.box(-.77f+j*.15f,i*.93f,.552f,.069f,.158f,.011f,Seal);
        for(int j=0;j<2;j++){
            g.panel(-2.254f,.696f*i,1.25f+.47f*j,.062f,.142f,.078f,Steel);
            g.rod(-2.30f,.697f*i,1.21f+.47f*j,-2.30f,.697f*i,1.297f+.47f*j,.022f,Edge);
        }
        for(int j=0;j<7;j++)g.box(-2.353f,i*.83f,1.006f+.024f*j,.009f,.118f,.005f,0x992115);
    }
    g.rod(-2.23f,.072f,1.99f,-2.51f,.072f,2.76f,.007f,Steel,7);
    g.rod(-2.38f,.012f,.43f,-2.38f,.012f,.51f,.041f,Alloy);
    g.rod(-2.422f,.021f,.43f,-2.345f,.021f,.43f,.026f,Rescue);
    // Roof basket and amber work lights. Rack deck is 2.16 m above ground.
    for (int i=0; i<6; ++i)
    {
        const float x=-1.935f+.462f*float(i);
        g.box(x,0,2.132f,.112f,1.774f,.056f,Steel);
    }
    for (int i=-1; i<=1; i+=2)
    {
        const float s=float(i);
        g.box(-.785f,.678f*s,2.076f,2.487f,.068f,.09f,Seal);
        g.box(-.785f,.859f*s,2.154f,2.502f,.04f,.049f,Steel);
        g.rod(-2.02f,.859f*s,2.265f,.45f,.859f*s,2.265f,.021f,Edge);
        for (int j=0;j<4;++j)
        {
            const float x=-2.02f+.822f*float(j);
            g.box(x,.859f*s,2.2f,.032f,.035f,.133f,Steel);
        }
        g.box(.465f,.603f*s,2.181f,.116f,.267f,.129f,Seal);
        g.box(.527f,.603f*s,2.181f,.014f,.224f,.082f,Reflector);
    }
    g.rod(-2.02f,-.859f,2.265f,-2.02f,.859f,2.265f,.021f,Edge);
    g.rod(.45f,-.859f,2.265f,.45f,.859f,2.265f,.021f,Edge);

    // Tailgate glass, brake lamps, receiver, rear-mounted can and spare.
    g.panel(-2.161f,0,.954f,.164f,1.736f,.567f,Paint);
    g.panel(-2.190f,0,1.606f,.136f,1.765f,.691f,Paint);
    g.box(-2.26f,0,1.606f,.029f,1.598f,.562f,Seal);
    g.box(-2.28f,0,1.616f,.018f,1.53f,.488f,Glass);
    g.box(-2.294f,0,1.809f,.015f,1.527f,.085f,Sky);
    g.box(-2.299f,-.27f,1.43f,.024f,.588f,.025f,Seal);
    g.box(-2.272f,0,1.934f,.048f,.54f,.049f,0xC92D1C);
    g.panel(-2.274f,0,.622f,.246f,2.015f,.175f,Steel);
    g.box(-2.334f,0,.724f,.144f,1.99f,.041f,Edge);
    g.box(-2.347f,0,.500f,.207f,.14f,.112f,Seal);
    for (int i=-1; i<=1; i+=2)
    {
        const float s=float(i);
        g.box(-2.248f,.829f*s,1.023f,.122f,.172f,.461f,Seal);
        g.box(-2.318f,.829f*s,1.084f,.031f,.132f,.257f,0x992115);
        g.box(-2.337f,.829f*s,1.13f,.022f,.103f,.137f,0xFE4431);
        g.box(-2.319f,.829f*s,.903f,.034f,.129f,.062f,0xFFE4A2);
        g.box(-2.319f,.829f*s,.826f,.034f,.129f,.063f,Reflector);
        g.box(-2.407f,.724f*s,.63f,.038f,.123f,.064f,0xE44420);
        g.box(-2.366f,.562f*s,.512f,.141f,.091f,.106f,Rescue);
    }
    // White-on-charcoal K4 plate.
    g.box(-2.412f,0,.626f,.046f,.461f,.16f,Seal);
    g.box(-2.439f,-.094f,.627f,.013f,.018f,.115f,0xF9E7B9);
    g.box(-2.439f,-.057f,.654f,.013f,.094f,.018f,0xF9E7B9,0,0,38);
    g.box(-2.439f,-.057f,.600f,.013f,.094f,.018f,0xF9E7B9,0,0,-38);
    g.box(-2.439f,.078f,.627f,.013f,.018f,.115f,0xF9E7B9);
    g.box(-2.439f,.056f,.616f,.013f,.099f,.018f,0xF9E7B9);
    g.box(-2.439f,.031f,.647f,.013f,.086f,.018f,0xF9E7B9,0,0,55);
    // The can's cage and handle project slightly from the steel box.
    g.panel(-2.361f,-.449f,1.134f,.179f,.401f,.554f,0xA43920);
    g.box(-2.376f,-.448f,1.427f,.083f,.194f,.066f,0x7F321D);
    g.box(-2.45f,-.449f,1.134f,.025f,.502f,.032f,0xC75628,0,0,52);
    g.box(-2.45f,-.449f,1.134f,.025f,.502f,.032f,0xC75628,0,0,-52);
    for (int i=-1; i<=1; i+=2)
        g.box(-2.468f,-.449f+.175f*float(i),1.134f,.041f,.034f,.592f,Steel);
    g.box(-2.428f,-.449f,.841f,.172f,.434f,.057f,Steel);
    auto spare = [&](float rear, float radius, int color)
    {
        g.rod(-2.265f,.266f,1.315f, rear,.266f,1.315f,radius,color,24);
    };
    spare(-2.524f,.400f,Tire);
    spare(-2.543f,.347f,0x343432);
    spare(-2.556f,.304f,Tire);
    spare(-2.567f,.229f,Edge);
    spare(-2.575f,.195f,Seal);
    float y=1,z=0;
    for (int i=0;i<24;++i)
    {
        g.box(-2.385f,.266f+.401f*y,1.315f+.401f*z,.303f,.052f,.077f,0x393631,0,0,15.f*float(i));
        const float nextY=.965925826f*y-.258819045f*z;
        z=.258819045f*y+.965925826f*z;
        y=nextY;
    }
    for (int i=0; i<4; ++i)
        g.box(-2.579f,.266f,1.315f,.034f,.388f,.048f,Steel,0,0,45.f*float(i));
    spare(-2.609f,.084f,0x8A7757);
    for(int i=0;i<24;i++){
        float a=15.f*i*deg;
        float u=cosr(a),v=sinr(a);
        g.rod(-2.546f,.266f+.21f*u,1.315f+.21f*v,-2.59f,.266f+.21f*u,1.315f+.21f*v,.009f,Alloy,7);
        if(i%3==0)g.rod(-2.56f,.266f+.106f*u,1.315f+.106f*v,-2.604f,.266f+.106f*u,1.315f+.106f*v,.015f,Alloy,7);
        g.box(-2.54f,.266f+.362f*u,1.315f+.362f*v,.028f,.064f,.041f,Tire,0,0,15.f*i);
    }
}
}
