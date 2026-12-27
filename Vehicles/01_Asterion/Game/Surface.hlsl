// Body of an Unreal Material Custom expression. Float4 output = linear color, roughness.
// Inputs: Albedo (float3), ORM (float3), Masks (float3), Dust, Mud, Wet, Response (floats)
// Additional Output named MetalOut (float1). Pass 1 for Response on opaque surfaces,
// 0.24 for glass/lens materials. Do not gamma-decode sRGB a second time.
float3 w = saturate(Masks * float3(Dust,Mud,Wet) * float3(.43,.83,.95) * Response);
float3 c = lerp(Albedo,float3(.445,.32,.188),w.r);
c = lerp(c,float3(.080,.040,.022),w.g);
c *= lerp(float3(1,1,1),float3(.2705,.2307,.2051),w.b);
float r = lerp(lerp(lerp(ORM.g,.79,w.r),.88,w.g),.155,w.b);
MetalOut = ORM.b*(1-w.g);
return float4(c,r);
