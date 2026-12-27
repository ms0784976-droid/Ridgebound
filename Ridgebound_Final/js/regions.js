'use strict';
// Region distances describe the available trail network. Routes have separate lengths.
const regions = [
  {
    id: 'blackpine', timeRoute: 'pine-lookout', scene: 'summit', place: ['Blackpine Forest', 'غابة بلاك باين'],
    altitude: 1840, temp: 8, weather: 'rain', forecast: ['Steady rain', 'أمطار متواصلة'],
    ground: ['Mud & rock', 'طين وصخور'], distance: 64, difficulty: 2,
    description: [
      'Rain turns the old logging roads to mud. Follow the river through dense pines to the mountain pass.',
      'تحوّل الأمطار طرق الحطّابين إلى طين. اتبع النهر عبر غابات الصنوبر الكثيفة حتى الممر الجبلي.'
    ],
    advisory: [
      'The river is rising. Take the upper ford at the sawmill and keep clear of the soft banks.',
      'منسوب النهر يرتفع. اسلك المعبر العلوي عند المنشرة وابتعد عن الضفاف الرخوة.'
    ]
  },
  {
    id: 'whitefall', timeRoute: 'ice-supply', scene: 'boreal', place: ['Whitefall Mountains', 'جبال وايت فول'],
    altitude: 2430, temp: -12, weather: 'snow', forecast: ['Blizzard', 'عاصفة ثلجية'],
    ground: ['Snow & ice', 'ثلج وجليد'], distance: 48, difficulty: 4,
    description: [
      'A narrow shelf road cuts across the frozen ridge. Blowing snow hides the bends above the tree line.',
      'طريق ضيق يحاذي الحافة المتجمدة. تخفي الثلوج المتطايرة المنعطفات فوق خط الأشجار.'
    ],
    advisory: [
      'Ice covers the shaded hairpins. Leave room between trucks and watch for the orange marker posts.',
      'يغطي الجليد المنعطفات الحادة المظللة. اترك مسافة بين المركبات وراقب أعمدة الإرشاد البرتقالية.'
    ]
  },
  {
    id: 'redmesa', timeRoute: 'mesa-ledge', scene: 'ember', place: ['Red Mesa Desert', 'صحراء ريد ميسا'],
    altitude: 1260, temp: 32, weather: 'sun', forecast: ['Clear skies', 'سماء صافية'],
    ground: ['Sand & shale', 'رمل وصخر'], distance: 82, difficulty: 3,
    description: [
      'Sand drifts across the canyon floor. Climb the red rock steps to reach the high desert plateau.',
      'تغطي الرمال قاع الوادي. تسلّق الدرجات الصخرية الحمراء للوصول إلى الهضبة الصحراوية.'
    ],
    advisory: [
      'The wash narrows beyond the arch. Scout the exit before bringing a long wheelbase through.',
      'يضيق مجرى السيل بعد القوس الصخري. استطلع المخرج قبل المرور بالمركبات الطويلة.'
    ]
  }
];
const regionById = (id) => regions.find(r => r.id === id);
const regionArt = (r) => 'assets/regions/' + r.id + '.jpg';
const difficultyNames = [['Easy','سهل'], ['Medium','متوسط'], ['Hard','صعب'], ['Extreme','قاسٍ']];
