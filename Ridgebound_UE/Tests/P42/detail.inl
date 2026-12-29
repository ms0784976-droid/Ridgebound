// Small groups at wet margins, with an open sight line through the fork.
    if(Region==0 && g.place){
        for(int i=0;i<84;i++){
            const unsigned r=hash(unsigned((chunk+3)*7529+i*193));
            const float x=100*chunk+unit(r)*100.f;
            if(yard(x)>.01f || absr(x-pass::span(x))<16)continue;
            const float safe=bypass(x),lane=road(x);
            float y=(i%2?safe:lane)+(r&8?1:-1)*(3.9f+5*unit(hash(r+1)));
            const float gap=minr(absr(y-safe),absr(y-lane));
            if(gap<3.65f || water(x,y)>.02f)continue;
            if(i%3==0 && mud(x,lane)<.4f){
                for(int j=0;j<4;j++){
                    const float dx=.54f*unit(hash(r+j*13)),dy=.35f*unit(hash(r+6*j));
                    float size=.033f+.092f*unit(hash(r+2+j));
                    boulder(g,{x+dx,y+dy,ground(x+dx,y+dy)-size*.21f},{size,size*.77f,.027f},r+j,0,0x766751);
                }
            }else{
                const int species=mud(x,lane)>.48f && absr(y-lane)<10?10:i%3?8:6;
                for(int j=0;j<3;j++){
                    float xx=x+.73f*unit(hash(r+31*j)),yy=y+.26f*j;
                    float h=(.26f+.44f*unit(hash(r+j)))*(species==10?1.6f:1.f);
                    if(minr(absr(yy-road(xx)),absr(yy-bypass(xx)))>3.2f)
                        plant(g,xx,yy,ground(xx,yy)-h*.08f,h,1.3f,hash(r+j),species);
                }
            }
        }
        // Outcrops beyond the reachable strip use original instanced rock meshes.
        for(int i=0;i<14;i++){
            const unsigned r=hash((chunk+3)*839+i);
            const float x=100*chunk+unit(r)*100,y=(i%2?1:-1)*(99+8*unit(hash(r)));
            const float w=1.8f+4*unit(hash(r+1));
            boulder(g,{x,y,ground(x,y)-w*.32f},{w,w*.8f,w*1.1f},r,0,0x777369);
        }
    }
