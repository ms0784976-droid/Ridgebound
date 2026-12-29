#include "Dispatch.h"
#include "Trail.h"
#include "Widgets/SOverlay.h"
#include "Widgets/SBoxPanel.h"
#include "Jobs.h"
#include "Sim/Drive.h"
#include "Widgets/Layout/SBorder.h"
#include "Widgets/Text/STextBlock.h"
#include "Styling/CoreStyle.h"
#include "GameFramework/PlayerController.h"

TSharedRef<SWidget> UDispatch::RebuildWidget(){
 const auto Gold=FLinearColor(1,.62f,.19f);
 return SNew(SOverlay)
 +SOverlay::Slot().HAlign(HAlign_Center).VAlign(VAlign_Top).Padding(0,24,0,0)
 [SAssignNew(Card,SBorder).BorderImage(FCoreStyle::Get().GetBrush("WhiteBrush"))
 .BorderBackgroundColor(FLinearColor(.009f,.022f,.027f,.94f)).Padding(FMargin(23,12))
 [SNew(SVerticalBox)
 +SVerticalBox::Slot().AutoHeight()[SAssignNew(Title,STextBlock).Justification(ETextJustify::Center)
 .Font(FCoreStyle::GetDefaultFontStyle("Bold",16)).ColorAndOpacity(Gold)]
 +SVerticalBox::Slot().AutoHeight().Padding(0,5,0,0)[SAssignNew(Hint,STextBlock).Justification(ETextJustify::Center)
 .Font(FCoreStyle::GetDefaultFontStyle("Regular",16))]
 +SVerticalBox::Slot().AutoHeight()[SAssignNew(Menu,STextBlock).Font(FCoreStyle::GetDefaultFontStyle("Regular",15))]]];
}
void UDispatch::ReleaseSlateResources(bool Children){
 Super::ReleaseSlateResources(Children);Title.Reset();Hint.Reset();Menu.Reset();Card.Reset();
 for(auto& Text:Last)Text.Reset();
}
void UDispatch::Update(ATrailRig& R){
 if(!Title || !R.Drive)return;
 const auto& D=*R.Drive;const auto& S=D.s;
 const auto& J=jobs::Board[R.Contract];
 const bool Ar=R.Arabic;
 auto T=[Ar](const TCHAR* A,const TCHAR* E){return FString(Ar?A:E);};
 const bool Survey=rb::Survey;
 const bool Open=R.bStopped || R.ShowGuide;
 auto Key=[&](int I){return R.Bindings[I].ToString();};
 FString Top=FString::Printf(TEXT("%s    /    %s    ·    %d CR"),J.Map?TEXT("WHITEFALL"):TEXT("BLACKPINE"),Ar?J.AR:J.EN,J.Pay);
 FString Tip;
 const auto* Gates=Survey?rb::posts:rb::deliveryGates;
 int Left=FMath::RoundToInt((S.passed<4?Gates[S.passed]:3200)-S.x);
 if(S.stage==0)Tip=Key(4)+T(TEXT("    ابدأ المسح"),TEXT("    Start survey"));
 if(!S.stage&&!Survey)Tip=Key(4)+T(TEXT("    حمّل المؤن   350 كغ"),TEXT("    Load 350 kg of supplies"));
 if(S.stage==1){
  if(S.passed<4 && Left< -8)Tip=T(TEXT("فاتتك علامة، ارجع إليها أو اضغط "),TEXT("Missed post. Reverse or recover with "))+Key(8);
  else if(S.x>3190)Tip=Key(4)+T(TEXT("    توقّف وأكمل العقد"),TEXT("    Stop and finish contract"));
  else if(Survey&&S.passed<3&&Left<110)Tip=T(TEXT("خفّف إلى أقل من 18 كم/س عند الوتد"),TEXT("Pass the survey post below 18 km/h"));
  else if(S.x<80)Tip=Key(0)+T(TEXT("    انطلق   •   حرّك الماوس للنظر"),TEXT("    Drive   /   Move mouse to look"));
  else if(S.x<190)Tip=Key(5)+T(TEXT("    الترس المنخفض   •   دعسة خفيفة مع Shift"),TEXT("    Low gear    /    Shift for gentle throttle"));
  else if((S.x<355)||(S.x>1400&&S.x<1580))Tip=T(TEXT("الأزرق أطول وأسهل   •   الذهبي أقصر وأصعب"),TEXT("Blue takes the long way   /   Gold is steeper or wet"));
  else if((S.x>355&&S.x<455)||(S.x>1580&&S.x<1730))Tip=Key(6)+T(TEXT("    اربط الونش قبل الغوص واسحب بـ "),TEXT("    Attach winch   /   Hold "))+Key(7);
  else if((S.x>1260&&S.x<1387)||(S.x>2410&&S.x<2538))Tip=T(TEXT("جسر ضيق   •   خفّف قبل الحواجز"),TEXT("Narrow bridge   /   Slow before the rails"));
  else Tip=T(S.passed==4?TEXT("المخيم"):TEXT("العلامة التالية"),S.passed==4?TEXT("Camp"):TEXT("Next post"))+FString::Printf(TEXT("   %d m"),FMath::Max(0,Left));
  Top=FString(J.Map?TEXT("WHITEFALL"):TEXT("BLACKPINE"))+TEXT("   •   ")+(Ar?J.AR:J.EN)+TEXT("   •   ")+
    (Ar?FString::Printf(TEXT("علامات %d من 4"),S.passed):FString::Printf(TEXT("Posts %d / 4"),S.passed));
 }
 if(S.stage==2)Tip=T(TEXT("اكتمل العقد   •   الرصيد "),TEXT("Contract complete    /    Balance "))+FString::FromInt(S.credits)+T(TEXT(" نقطة     •     العقود   P"),TEXT(" CR     •     Contracts   P"));
 if(D.noticeTime>0){
  switch(D.notice){
   case rb::StopFirst:Tip=T(TEXT("توقف أولاً"),TEXT("Stop first"));break;
   case rb::AtMill:Tip=T(TEXT("عد إلى المنشرة"),TEXT("Return to the mill"));break;
   case rb::AtCamp:Tip=T(TEXT("أكمل الطريق إلى المخيم"),TEXT("Continue to camp"));break;
   case rb::NoShortcut:Tip=T(TEXT("مر بكل العلامات أولاً"),TEXT("Visit every post first"));break;
   case rb::OutOfReach:Tip=T(TEXT("لا مرساة واضحة ضمن 32 م"),TEXT("No clear anchor within 32 m"));break;
   case rb::Repositioned:Tip=T(TEXT("عدت إلى آخر نقطة آمنة"),TEXT("Returned to safe ground"));break;
   case rb::Serviced:Tip=T(TEXT("تم الإصلاح"),TEXT("Repair complete"));break;
   case rb::AtLimit:Tip=T(TEXT("عائق صلب   •   ارجع للخلف"),TEXT("Solid obstacle   /   Reverse"));break;
   default:break;
  }
 }
 if(S.stuck>1.6f)Tip=Key(5)+T(TEXT("    خفّف الدعس أو اربط الونش   "),TEXT("    Ease off or attach winch   "))+Key(6);
 if(S.anchor>=0)Tip=S.hot?T(TEXT("انتظر حتى يبرد الونش"),TEXT("Winch cooling")):Key(7)+T(TEXT("    اسحب   •   فك الحبل   "),TEXT("    Pull    /    Detach   "))+Key(6)+FString::Printf(TEXT("    %.1f m"),S.winchLength);
 if(S.coolantHeat>.35f)Tip=T(TEXT("حرارة مرتفعة   •   توقف ثم H و T"),TEXT("Overheating   /   Park H and repair T"));
 if(S.stalled)Tip=T(TEXT("غمر الماء المحرك   •   استرداد   "),TEXT("Flooded engine   /   Recover   "))+Key(8);
 if(R.MessageSeconds>0&&R.Message.Contains(TEXT("failed")))Tip=T(TEXT("تعذّر الحفظ   •   احتفظنا بالسجل السابق"),TEXT("Save failed   /   Previous record kept"));
 if(R.bExercise)Top=T(TEXT("تدريب دون حفظ"),TEXT("Practice   /   Not saved"));
 FString List;
 if(R.MessageSeconds>0 && S.stage<2 && R.Message.StartsWith(TEXT("Trail restored")))Tip=T(TEXT("استعدنا رحلتك   •   فرامل الوقوف مفعّلة"),TEXT("Restored    /    Parking brake on"));
 if(R.MessageSeconds>0 && R.Message.StartsWith(TEXT("No valid")))Tip=T(TEXT("لا يوجد حفظ صالح هنا"),TEXT("No valid save here"));
 if(Open){
  Top=T(R.bStopped?TEXT("توقّف مؤقت"):TEXT("دليل القيادة"),R.bStopped?TEXT("PAUSED"):TEXT("FIELD GUIDE"))+(Ar?FString::Printf(TEXT("   •   الملف %d   •   الرصيد %d"),R.Slot,S.credits):FString::Printf(TEXT("   •   Slot %d   •   %d CR"),R.Slot,S.credits));
  Tip=TEXT("P   ")+T(TEXT("متابعة"),TEXT("Resume"))+TEXT("     F2   العربية / English");
  List=TEXT("\n");
  if(!R.ShowGuide && !R.Listening){
  for(int I=0;I<3;I++){
   const auto& B=jobs::Board[I];
   List+=(Ar?FString::Printf(TEXT("  %d    %s    /    %s     •    %d نقطة  %s\n\n"),I+1,B.Map?TEXT("Whitefall"):TEXT("Blackpine"),Ar?B.AR:B.EN,B.Pay,I==R.Contract?TEXT("◆"):TEXT("")):FString::Printf(TEXT("  %d    %s    /    %s     •    %d CR  %s\n\n"),I+1,B.Map?TEXT("Whitefall"):TEXT("Blackpine"),Ar?B.AR:B.EN,B.Pay,I==R.Contract?TEXT("◆"):TEXT("")));
  }
  List+=T(TEXT("\nتبديل العقد عند التوقف بالأرقام   •   لكل عقد ومركبة حفظ مستقل\n"),TEXT("\nPause and press 1–3 to switch   /   Separate saves per vehicle and job\n"));
  List+=TEXT("F5   ")+T(TEXT("حفظ"),TEXT("Save"))+TEXT("     F9   ")+T(TEXT("استعادة"),TEXT("Restore"))+TEXT("     F6   ")+T(TEXT("ملف آخر"),TEXT("Next slot"))+TEXT("     Backspace   ")+T(TEXT("بدء جديد بعد ثانيتين"),TEXT("Reset after 2s"));
  List+=TEXT("\nF1   ")+T(TEXT("جودة الصورة   "),TEXT("Quality   "))+FString(R.Fast?TEXT("HighFast"):TEXT("High"));
  List+=T(TEXT("\n\nاضغط باستمرار على Tab لدليل التحكم   •   K لتحديد زر"),TEXT("\n\nHold Tab for controls    /    K selects a binding"));
  }else{
  List+=TEXT("\n")+Key(0)+TEXT(" / ")+Key(1)+TEXT(" / ")+Key(2)+TEXT(" / ")+Key(3)+T(TEXT("    قيادة     Space    فرامل     H    وقوف"),TEXT("    Drive     Space    Brake     H    Park"));
  List+=TEXT("\n")+Key(4)+T(TEXT("    تفاعل     "),TEXT("    Interact     "))+Key(5)+T(TEXT("   ترس منخفض     "),TEXT("    Low     "))+Key(6)+TEXT(" / ")+Key(7)+T(TEXT("    ربط وسحب"),TEXT("    Hook and reel"));
  List+=TEXT("\n")+Key(8)+T(TEXT("    إعادة تموضع بتكلفة 15 ثانية     H + T    إصلاح"),TEXT("    Recovery +15 s     H + T    Repair"));
  List+=T(TEXT("\nيد التحكم    RT / LT    قيادة     A    تفاعل     Y    منخفض     X / RB    ونش"),TEXT("\nPad    RT / LT    Drive     A    Interact     Y    Low     X / RB    Winch"));
  List+=TEXT("\nK   ")+T(TEXT("اختر مفتاحاً    Enter    غيّر     "),TEXT("Select binding    Enter    Change     "))+Key(R.BindIndex);
  if(R.Listening)List+=T(TEXT("    اضغط مفتاحاً أو زر يد من النوع نفسه"),TEXT("    Press another key or pad button"));
  }
  List+=FString::Printf(TEXT("\n\n%ds      %d m      %.0f%%   /   %.0f%%   /   %.0f%%    "),int(S.elapsed),int(S.checkpoint),100*(1-S.frameLoss),100*(1-S.axleLoss),100*(1-S.engineLoss))+T(TEXT("هيكل   •   عجلات   •   محرك"),TEXT("Body   /   Axles   /   Engine"));
  if(!R.ShowGuide && !R.Listening)List+=TEXT("\n")+T(TEXT("الزر الحالي     "),TEXT("Selected key     "))+Key(R.BindIndex)+T(TEXT("      •      Enter للتبديل"),TEXT("      •      Enter to swap"));
  if(R.MessageSeconds>0)List+=TEXT("\n")+(Ar?T(R.Message.Contains(TEXT("failed"))?TEXT("فشل الحفظ"):R.Message.StartsWith(TEXT("Saved"))?TEXT("تم التحقق من الحفظ"):TEXT("راجع حالة الرحلة"),TEXT("")):R.Message);
 }
 FString Values[]={Top,Tip,List};
 TSharedPtr<STextBlock> Labels[]={Title,Hint,Menu};
 for(int I=0;I<3;I++)if(Last[I]!=Values[I]){
  Last[I]=Values[I];Labels[I]->SetText(FText::FromString(Values[I]));
  Labels[I]->SetTextFlowDirection(Ar?ETextFlowDirection::RightToLeft:ETextFlowDirection::LeftToRight);
 }
 Menu->SetJustification(Ar?ETextJustify::Right:ETextJustify::Left);
 Menu->SetVisibility(Open?EVisibility::Visible:EVisibility::Collapsed);
}
