// Dry mono synthesis at source. No recordings or changes to device settings.
void ATrailRig::UpdateMotor(){
 if(!Motor || !Drive)return;
 if(MotorVoice)MotorVoice->SetPaused(bStopped);
 if(bStopped)return;
 const auto& S=Drive->s;
 const float speed=FMath::Clamp(FMath::Abs(S.speed)/13.f,0.f,1.f);
 const float load=FMath::Clamp(FMath::Abs(S.accel)*.19f+FMath::Abs(S.slip)*.48f+S.sink*2,0.f,1.f);
 const float target=S.stalled?0.f:.07f+.12f*load+.036f*speed;
 const float road=speed*(rb::Region?.037f:.062f);
 const float wet=FMath::Min(.23f,speed*(S.ford*.65f+S.sink*.52f)+S.soft*FMath::Abs(S.slip)*.09f);
 for(int Block=0;Block<6 && Motor->GetAvailableAudioByteCount()<4800;Block++){
  int16 Samples[480];
  for(int16& PCM:Samples){
   MotorHz+=(FMath::Clamp(S.rpm,650.f,4700.f)/60.f-MotorHz)*.0012f;
   MotorGain+=(target-MotorGain)*.0018f;
   MotorPhase+=MotorHz/24000.f;
   if(MotorPhase>=1.f)MotorPhase-=1.f;
   const float p=6.2831853f*MotorPhase;
   const float pulse=FMath::Sin(2*p)+.38f*FMath::Sin(4*p+.2f)+.17f*FMath::Sin(7*p)+.26f*FMath::Sin(p);
   const float noise=MotorRandom.FRandRange(-1.f,1.f);
   MotorSlow+=.038f*(noise-MotorSlow);
   MotorFast+=.33f*(noise-MotorFast);
   const float mix=MotorGain*(pulse+.61f*MotorSlow)+road*(MotorFast+.14f*noise)
      +wet*(.95f*MotorSlow+.48f*MotorFast)*(1+.34f*FMath::Sin(.5f*p)*FMath::Sin(.5f*p));
   PCM=int16(31000.f*FMath::Clamp(mix,-1.f,1.f));
  }
  Motor->QueueAudio(reinterpret_cast<const uint8*>(Samples),sizeof Samples);
 }
}
