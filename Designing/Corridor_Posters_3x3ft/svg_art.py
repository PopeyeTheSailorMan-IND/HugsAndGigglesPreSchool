"""
Bespoke multi-layered storybook SVG illustration library for
Hugs and Giggles — Corridor Posters (3 x 3 ft, 16 posters).
"""

# ---------------------------------------------------------------------------
# P01 — Parts of a Plant (Full botanical cross-section SVG mural background)
# ---------------------------------------------------------------------------
PLANT_SCENE_SVG = """
<svg viewBox="0 0 1200 1200" width="1200" height="1200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <linearGradient id="skyG" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#EBF7FF"/>
      <stop offset="55%" stop-color="#FEFCE8"/>
      <stop offset="100%" stop-color="#FDF4D5"/>
    </linearGradient>
    <linearGradient id="soilTop" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#A66B3F"/>
      <stop offset="100%" stop-color="#7C4A26"/>
    </linearGradient>
    <linearGradient id="soilDeep" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#6E3F1E"/>
      <stop offset="100%" stop-color="#4B2A13"/>
    </linearGradient>
    <linearGradient id="stemG" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#2E8B42"/>
      <stop offset="50%" stop-color="#4CB959"/>
      <stop offset="100%" stop-color="#257034"/>
    </linearGradient>
    <linearGradient id="leafL" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#66CC62"/>
      <stop offset="100%" stop-color="#2D8B41"/>
    </linearGradient>
    <linearGradient id="leafR" x1="1" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="#74D66D"/>
      <stop offset="100%" stop-color="#2E8B42"/>
    </linearGradient>
    <radialGradient id="sunG" cx="50%" cy="50%" r="50%">
      <stop offset="0%" stop-color="#FFE45E"/>
      <stop offset="70%" stop-color="#FACC15"/>
      <stop offset="100%" stop-color="#F59E0B"/>
    </radialGradient>
    <radialGradient id="tomG" cx="35%" cy="32%" r="68%">
      <stop offset="0%" stop-color="#FF7B5C"/>
      <stop offset="52%" stop-color="#EF4444"/>
      <stop offset="100%" stop-color="#B91C1C"/>
    </radialGradient>
    <radialGradient id="flwCenter" cx="40%" cy="35%" r="65%">
      <stop offset="0%" stop-color="#B45309"/>
      <stop offset="100%" stop-color="#713F12"/>
    </radialGradient>
    <filter id="softSh" x="-15%" y="-15%" width="130%" height="130%">
      <feDropShadow dx="0" dy="6" stdDeviation="8" flood-color="#5C3A16" flood-opacity="0.16"/>
    </filter>
    <filter id="paperGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.65" numOctaves="3" result="n"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.4  0 0 0 0 0.35  0 0 0 0 0.25  0 0 0 0.04 0" in="n"/>
    </filter>
  </defs>

  <!-- Sky -->
  <rect width="1200" height="1200" fill="url(#skyG)"/>
  <!-- Soft pastel clouds -->
  <g fill="#FFFFFF" opacity="0.72">
    <path d="M90,260 Q105,220 148,224 Q175,192 222,208 Q265,205 276,242 Q305,248 298,274 L84,274 Q74,264 90,260Z"/>
    <path d="M895,210 Q912,175 952,180 Q985,150 1030,168 Q1072,165 1084,198 Q1112,206 1102,228 L890,228 Z"/>
  </g>

  <!-- Golden Sun (top-left) -->
  <g transform="translate(155,195)">
    <g stroke="#FACC15" stroke-width="10" stroke-linecap="round" opacity="0.65">
      <line x1="0" y1="-92" x2="0" y2="-118"/>
      <line x1="65" y1="-65" x2="84" y2="-84"/>
      <line x1="92" y1="0" x2="118" y2="0"/>
      <line x1="65" y1="65" x2="84" y2="84"/>
      <line x1="-65" y1="-65" x2="-84" y2="-84"/>
      <line x1="-92" y1="0" x2="-114" y2="0"/>
      <line x1="-65" y1="65" x2="-82" y2="82"/>
      <line x1="0" y1="92" x2="0" y2="112"/>
    </g>
    <circle r="76" fill="#FDE68A" opacity="0.45"/>
    <circle r="58" fill="url(#sunG)"/>
    <circle cx="-18" cy="-16" r="14" fill="#FFFBEB" opacity="0.45"/>
  </g>

  <!-- Friendly Rain Cloud (top-right) -->
  <g transform="translate(1015,215)" filter="url(#softSh)">
    <path d="M-98,28 Q-108,-6 -70,-12 Q-56,-52 -10,-48 Q28,-74 70,-42 Q108,-36 104,4 Q122,22 98,40 L-88,40 Q-108,38 -98,28Z" fill="#BAE6FD" stroke="#7DD3FC" stroke-width="3"/>
    <path d="M-76,22 Q-82,0 -52,-5 Q-40,-38 -2,-34 Q28,-54 58,-28 Q86,-22 84,4 Q96,18 80,28 L-68,28 Z" fill="#E0F2FE"/>
    <!-- Raindrops -->
    <g fill="#38BDF8">
      <path d="M-54,58 C-62,74 -64,84 -54,88 C-44,84 -46,74 -54,58Z"/>
      <path d="M-14,76 C-22,92 -24,102 -14,106 C-4,102 -6,92 -14,76Z"/>
      <path d="M26,56 C18,72 16,82 26,86 C36,82 34,72 26,56Z"/>
      <path d="M62,78 C54,94 52,104 62,108 C72,104 70,94 62,78Z"/>
      <path d="M-34,118 C-41,132 -43,140 -34,144 C-25,140 -27,132 -34,118Z"/>
      <path d="M44,122 C37,136 35,144 44,148 C53,144 51,136 44,122Z"/>
    </g>
  </g>

  <!-- Soft rolling background hills -->
  <path d="M0,785 Q240,715 520,765 Q820,810 1200,730 L1200,820 L0,820Z" fill="#CFEBC3" opacity="0.65"/>
  <path d="M0,805 Q310,745 640,790 Q940,825 1200,765 L1200,835 L0,835Z" fill="#A7DA93" opacity="0.82"/>

  <!-- Grass tufts behind stem -->
  <g fill="#5DBB63">
    <path d="M510,805 Q495,762 478,742 Q512,758 525,798Z"/>
    <path d="M525,805 Q530,750 548,728 Q548,765 538,805Z"/>
    <path d="M665,805 Q672,758 696,735 Q692,775 680,805Z"/>
    <path d="M160,812 Q145,768 128,750 Q162,772 172,812Z"/>
    <path d="M1030,808 Q1042,762 1068,744 Q1058,780 1044,808Z"/>
  </g>

  <!-- Soil cross-section layers -->
  <path d="M0,802 Q300,785 600,800 Q900,815 1200,794 L1200,1200 L0,1200Z" fill="url(#soilTop)"/>
  <path d="M0,885 Q260,865 600,895 Q920,920 1200,878 L1200,1200 L0,1200Z" fill="url(#soilDeep)"/>
  <!-- Lush green turf rim -->
  <path d="M0,795 Q300,776 600,793 Q900,810 1200,786 L1200,814 Q900,834 600,818 Q300,802 0,819Z" fill="#4CAF50"/>

  <!-- Pebbles & soil speckles -->
  <g fill="#5D3418" opacity="0.55">
    <ellipse cx="145" cy="940" rx="22" ry="12"/>
    <ellipse cx="265" cy="1025" rx="16" ry="10"/>
    <ellipse cx="975" cy="985" rx="24" ry="13"/>
    <ellipse cx="1065" cy="915" rx="15" ry="9"/>
    <ellipse cx="380" cy="860" rx="12" ry="7"/>
    <ellipse cx="810" cy="1055" rx="18" ry="10"/>
    <circle cx="195" cy="895" r="5"/><circle cx="315" cy="955" r="4"/>
    <circle cx="880" cy="945" r="5"/><circle cx="1015" cy="1060" r="6"/>
  </g>
  <g fill="#C9A581" opacity="0.55">
    <ellipse cx="220" cy="975" rx="16" ry="9"/>
    <ellipse cx="1030" cy="960" rx="13" ry="8"/>
    <ellipse cx="330" cy="1065" rx="19" ry="10"/>
    <ellipse cx="755" cy="918" rx="11" ry="6"/>
  </g>

  <!-- Winding Plant Roots underground -->
  <g fill="none" stroke-linecap="round" filter="url(#softSh)">
    <path d="M598,808 C592,865 568,905 552,960 C538,1005 505,1035 468,1072" stroke="#F6E2B3" stroke-width="18"/>
    <path d="M604,808 C610,875 632,918 655,972 C674,1016 708,1050 742,1080" stroke="#F3D9A1" stroke-width="16"/>
    <path d="M600,828 C596,900 606,960 598,1045 C595,1075 588,1095 584,1108" stroke="#EED092" stroke-width="13"/>
    <path d="M578,890 C542,908 498,915 445,948 C422,962 405,982 396,998" stroke="#F6E2B3" stroke-width="10"/>
    <path d="M558,950 C530,965 512,995 498,1022" stroke="#F6E2B3" stroke-width="7"/>
    <path d="M622,895 C662,905 705,922 748,954 C770,970 784,992 790,1006" stroke="#F3D9A1" stroke-width="10"/>
    <path d="M645,965 C678,976 705,998 725,1022" stroke="#F3D9A1" stroke-width="7"/>
    <path d="M598,970 C574,996 562,1025 554,1058" stroke="#EED092" stroke-width="6"/>
    <path d="M605,985 C628,1015 642,1045 648,1078" stroke="#EED092" stroke-width="6"/>
  </g>
  <!-- Root highlight fine strands -->
  <g fill="none" stroke="#FFF9E6" stroke-width="3" stroke-linecap="round" opacity="0.65">
    <path d="M594,812 C588,864 566,904 550,956"/>
    <path d="M604,812 C610,872 630,914 652,964"/>
  </g>

  <!-- Sprouting Seed inside soil (lower right) -->
  <g transform="translate(888,925)" filter="url(#softSh)">
    <path d="M-2,2 C-16,-24 -2,-52 20,-56 C18,-34 10,-16 4,4Z" fill="#74D66D"/>
    <path d="M-12,-4 C-38,-24 -42,-42 -22,-48 C-14,-34 -10,-18 -6,-2Z" fill="#4CAF50"/>
    <ellipse cx="0" cy="14" rx="34" ry="22" transform="rotate(-18)" fill="#E6B980" stroke="#A66B3F" stroke-width="4"/>
    <ellipse cx="-6" cy="8" rx="16" ry="7" transform="rotate(-18)" fill="#F9E1BE" opacity="0.6"/>
  </g>

  <!-- MAIN PLANT STEM -->
  <g filter="url(#softSh)">
    <path d="M585,816 C586,690 590,560 596,425 C600,360 598,325 596,295 L616,295 C618,332 618,365 616,428 C614,562 616,692 618,816 Z" fill="url(#stemG)"/>
    <!-- Branches -->
    <path d="M595,620 C542,608 492,592 440,568" fill="none" stroke="#3CA44C" stroke-width="14" stroke-linecap="round"/>
    <path d="M610,565 C670,552 722,535 768,512" fill="none" stroke="#3CA44C" stroke-width="14" stroke-linecap="round"/>
    <path d="M598,468 C545,452 496,428 456,392" fill="none" stroke="#3CA44C" stroke-width="12" stroke-linecap="round"/>
    <path d="M610,420 C660,408 708,388 742,358" fill="none" stroke="#3CA44C" stroke-width="12" stroke-linecap="round"/>
    <path d="M598,708 C550,698 504,692 462,676" fill="none" stroke="#3CA44C" stroke-width="11" stroke-linecap="round"/>
  </g>

  <!-- Crisp Large Leaves -->
  <g filter="url(#softSh)">
    <!-- Lower left big leaf -->
    <path d="M475,678 C405,698 338,672 308,618 C374,598 448,618 485,668Z" fill="url(#leafL)"/>
    <path d="M475,670 C425,658 378,642 325,624" fill="none" stroke="#A7F3A0" stroke-width="4" stroke-linecap="round"/>
    <!-- Mid left big leaf -->
    <path d="M452,572 C372,566 306,522 292,456 C366,448 438,484 468,556Z" fill="url(#leafL)"/>
    <path d="M458,564 C408,528 360,498 310,468" fill="none" stroke="#B6F5B0" stroke-width="4" stroke-linecap="round"/>
    <!-- Upper left leaf -->
    <path d="M540,462 C478,430 434,376 436,326 C496,338 544,388 552,448Z" fill="url(#leafL)"/>
    <path d="M542,454 C506,412 474,372 448,338" fill="none" stroke="#B6F5B0" stroke-width="3.5" stroke-linecap="round"/>
    <!-- Mid right big leaf -->
    <path d="M726,524 C802,516 866,472 882,408 C808,402 742,440 712,508Z" fill="url(#leafR)"/>
    <path d="M718,516 C768,484 816,454 864,420" fill="none" stroke="#B6F5B0" stroke-width="4" stroke-linecap="round"/>
    <!-- Lower right leaf -->
    <path d="M620,680 C686,650 758,660 798,708 C734,740 662,728 618,690Z" fill="url(#leafR)"/>
    <path d="M626,685 C678,690 728,696 778,705" fill="none" stroke="#A7F3A0" stroke-width="4" stroke-linecap="round"/>
    <!-- Upper right leaf -->
    <path d="M682,386 C738,342 800,322 838,342 C812,398 748,426 688,402Z" fill="url(#leafR)"/>
    <path d="M690,392 C734,376 776,360 818,348" fill="none" stroke="#B6F5B0" stroke-width="3.5" stroke-linecap="round"/>
  </g>

  <!-- Glossy Red Fruit (Tomato) on right branch -->
  <g transform="translate(765,578)" filter="url(#softSh)">
    <ellipse cx="0" cy="4" rx="64" ry="56" fill="url(#tomG)"/>
    <!-- Highlight -->
    <ellipse cx="-24" cy="-18" rx="18" ry="11" transform="rotate(-28 -24 -18)" fill="#FFFFFF" opacity="0.45"/>
    <circle cx="-12" cy="-32" r="5" fill="#FFFFFF" opacity="0.55"/>
    <!-- Calyx crown -->
    <path d="M0,-44 L-10,-62 L-4,-48 L-28,-54 L-12,-42 L-30,-28 L-8,-36 L0,-22 L8,-36 L28,-28 L12,-42 L26,-54 L4,-48 L12,-62 Z" fill="#16A34A"/>
  </g>
  <!-- Smaller second tomato peeking on left-lower -->
  <g transform="translate(465,612) scale(0.58)" filter="url(#softSh)">
    <ellipse cx="0" cy="4" rx="64" ry="56" fill="url(#tomG)"/>
    <ellipse cx="-22" cy="-18" rx="18" ry="11" transform="rotate(-28 -22 -18)" fill="#FFFFFF" opacity="0.42"/>
    <path d="M0,-44 L-12,-60 L-4,-46 L-26,-50 L-10,-40 L0,-24 L10,-40 L26,-50 L4,-46 L12,-60 Z" fill="#16A34A"/>
  </g>

  <!-- BIG Blooming Golden Flower at top center -->
  <g transform="translate(602,292)" filter="url(#softSh)">
    <!-- Back petals -->
    <g fill="#F97316">
      <ellipse rx="24" ry="52" transform="rotate(22) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(67) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(112) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(157) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(202) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(247) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(292) translate(0,-66)"/>
      <ellipse rx="24" ry="52" transform="rotate(337) translate(0,-66)"/>
    </g>
    <!-- Front sunny yellow petals -->
    <g fill="#FACC15">
      <ellipse rx="24" ry="54" transform="rotate(0) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(45) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(90) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(135) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(180) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(225) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(270) translate(0,-64)"/>
      <ellipse rx="24" ry="54" transform="rotate(315) translate(0,-64)"/>
    </g>
    <circle r="48" fill="url(#flwCenter)"/>
    <!-- Subtle seed spiral dots -->
    <g fill="#FCD34D" opacity="0.55">
      <circle cx="-18" cy="-14" r="4"/><circle cx="14" cy="-18" r="4"/><circle cx="0" cy="-26" r="3.5"/>
      <circle cx="-24" cy="8" r="3.5"/><circle cx="22" cy="10" r="3.5"/><circle cx="-6" cy="24" r="4"/>
      <circle cx="12" cy="22" r="3.5"/><circle cx="-14" cy="4" r="3.5"/><circle cx="8" cy="2" r="3.5"/>
    </g>
    <!-- Cute gentle smiling flower center -->
    <circle cx="-14" cy="-6" r="4.5" fill="#FEF3C7"/>
    <circle cx="14" cy="-6" r="4.5" fill="#FEF3C7"/>
    <path d="M-12,10 Q0,22 12,10" fill="none" stroke="#FEF3C7" stroke-width="4" stroke-linecap="round"/>
  </g>

  <!-- Subtle paper texture overlay -->
  <rect width="1200" height="1200" filter="url(#paperGrain)" opacity="0.9"/>
</svg>
"""

# ---------------------------------------------------------------------------
# P05 — Handmade Felt Bunting & Linen Background SVG
# ---------------------------------------------------------------------------
FELT_BG_SVG = """
<svg viewBox="0 0 1200 1200" width="1200" height="1200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="linenGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" result="t"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.45  0 0 0 0 0.38  0 0 0 0 0.28  0 0 0 0.045 0" in="t"/>
    </filter>
    <filter id="feltSh" x="-20%" y="-20%" width="140%" height="140%">
      <feDropShadow dx="0" dy="5" stdDeviation="6" flood-color="#4A3728" flood-opacity="0.16"/>
    </filter>
  </defs>
  <rect width="1200" height="1200" fill="#FAF5EB"/>
  <!-- Soft corner radial warmth -->
  <circle cx="80" cy="80" r="340" fill="#FDE68A" opacity="0.22"/>
  <circle cx="1120" cy="100" r="340" fill="#BAE6FD" opacity="0.24"/>
  <circle cx="90" cy="1120" r="320" fill="#FBCFE8" opacity="0.18"/>
  <circle cx="1110" cy="1110" r="320" fill="#BBF7D0" opacity="0.22"/>

  <!-- Subtle dotted border frame -->
  <rect x="28" y="28" width="1144" height="1144" rx="44" fill="none" stroke="#E5D8C1" stroke-width="4" stroke-dasharray="10 14"/>

  <!-- Top-left felt bunting garland (tucked cleanly into corner away from title) -->
  <g filter="url(#feltSh)">
    <path d="M-10,165 Q105,115 215,-5" fill="none" stroke="#8C6D46" stroke-width="5" stroke-linecap="round"/>
    <polygon points="8,154 66,128 34,204" fill="#F97316"/>
    <polygon points="18,153 56,136 35,188" fill="none" stroke="#FFF7ED" stroke-width="2" stroke-dasharray="5 4"/>
    <polygon points="74,122 128,84 114,166" fill="#FACC15"/>
    <polygon points="83,121 120,95 111,150" fill="none" stroke="#FEFCE8" stroke-width="2" stroke-dasharray="5 4"/>
    <polygon points="134,78 180,30 182,110" fill="#0EA5E9"/>
    <polygon points="142,76 172,44 174,95" fill="none" stroke="#F0F9FF" stroke-width="2" stroke-dasharray="5 4"/>
  </g>
  <!-- Top-right felt bunting garland (tucked cleanly into corner away from title) -->
  <g filter="url(#feltSh)">
    <path d="M985,-5 Q1095,115 1210,165" fill="none" stroke="#8C6D46" stroke-width="5" stroke-linecap="round"/>
    <polygon points="1020,30 1066,78 1018,110" fill="#EC4899"/>
    <polygon points="1028,44 1058,76 1026,95" fill="none" stroke="#FDF2F8" stroke-width="2" stroke-dasharray="5 4"/>
    <polygon points="1072,84 1126,122 1086,166" fill="#0D2B6B"/>
    <polygon points="1080,95 1117,121 1089,150" fill="none" stroke="#EFF6FF" stroke-width="2" stroke-dasharray="5 4"/>
    <polygon points="1134,128 1192,154 1166,204" fill="#F97316"/>
    <polygon points="1144,136 1182,153 1165,188" fill="none" stroke="#FFF7ED" stroke-width="2" stroke-dasharray="5 4"/>
  </g>

  <!-- Felt wooden buttons & stars bottom corners -->
  <g filter="url(#feltSh)">
    <circle cx="88" cy="1108" r="28" fill="#D9A773"/>
    <circle cx="88" cy="1108" r="21" fill="none" stroke="#B07D4B" stroke-width="2"/>
    <circle cx="81" cy="1101" r="3.5" fill="#7C4D25"/><circle cx="95" cy="1101" r="3.5" fill="#7C4D25"/>
    <circle cx="81" cy="1115" r="3.5" fill="#7C4D25"/><circle cx="95" cy="1115" r="3.5" fill="#7C4D25"/>

    <circle cx="152" cy="1138" r="20" fill="#38BDF8"/>
    <circle cx="147" cy="1133" r="2.8" fill="#0369A1"/><circle cx="157" cy="1133" r="2.8" fill="#0369A1"/>
    <circle cx="147" cy="1143" r="2.8" fill="#0369A1"/><circle cx="157" cy="1143" r="2.8" fill="#0369A1"/>

    <circle cx="1112" cy="1108" r="28" fill="#FB923C"/>
    <circle cx="1112" cy="1108" r="21" fill="none" stroke="#C2410C" stroke-width="2"/>
    <circle cx="1105" cy="1101" r="3.5" fill="#7C2D12"/><circle cx="1119" cy="1101" r="3.5" fill="#7C2D12"/>
    <circle cx="1105" cy="1115" r="3.5" fill="#7C2D12"/><circle cx="1119" cy="1115" r="3.5" fill="#7C2D12"/>

    <circle cx="1048" cy="1138" r="20" fill="#4ADE80"/>
    <circle cx="1043" cy="1133" r="2.8" fill="#15803D"/><circle cx="1053" cy="1133" r="2.8" fill="#15803D"/>
    <circle cx="1043" cy="1143" r="2.8" fill="#15803D"/><circle cx="1053" cy="1143" r="2.8" fill="#15803D"/>

    <path d="M58,1018 l8,18 19,2 -14,13 4,19 -17,-9 -17,9 4,-19 -14,-13 19,-2z" fill="#FACC15"/>
    <path d="M1142,1018 l8,18 19,2 -14,13 4,19 -17,-9 -17,9 4,-19 -14,-13 19,-2z" fill="#F472B6"/>
  </g>
  <rect width="1200" height="1200" filter="url(#linenGrain)"/>
</svg>
"""

# ---------------------------------------------------------------------------
# P12 — Botanical Four-Seasons Garland Border SVG
# ---------------------------------------------------------------------------
BOTANICAL_MONTHS_BG_SVG = """
<svg viewBox="0 0 1200 1200" width="1200" height="1200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="pGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.7" numOctaves="3"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.42  0 0 0 0 0.36  0 0 0 0 0.28  0 0 0 0.04 0"/>
    </filter>
  </defs>
  <rect width="1200" height="1200" fill="#FEFBF3"/>
  <!-- Soft botanical watercolor corner glows -->
  <circle cx="60" cy="60" r="270" fill="#BAE6FD" opacity="0.22"/>
  <circle cx="1140" cy="60" r="270" fill="#FBCFE8" opacity="0.22"/>
  <circle cx="60" cy="1140" r="270" fill="#FDE68A" opacity="0.28"/>
  <circle cx="1140" cy="1140" r="270" fill="#BBF7D0" opacity="0.25"/>
  <!-- Top-left winter berries & evergreen sprig -->
  <g transform="translate(20,20)">
    <path d="M0,120 Q70,70 185,18" fill="none" stroke="#3B82F6" stroke-width="5" stroke-linecap="round" opacity="0.45"/>
    <path d="M22,102 Q10,60 42,46 Q56,82 22,102Z" fill="#60A5FA" opacity="0.65"/>
    <path d="M72,72 Q62,24 98,16 Q108,56 72,72Z" fill="#93C5FD" opacity="0.7"/>
    <path d="M128,44 Q122,4 156,2 Q162,36 128,44Z" fill="#3B82F6" opacity="0.5"/>
    <circle cx="52" cy="96" r="11" fill="#0D2B6B" opacity="0.75"/>
    <circle cx="72" cy="108" r="8" fill="#38BDF8" opacity="0.8"/>
    <circle cx="108" cy="66" r="9" fill="#0EA5E9" opacity="0.75"/>
    <!-- Delicate snowflake -->
    <g transform="translate(46,162)" stroke="#7DD3FC" stroke-width="4" stroke-linecap="round">
      <line x1="-18" y1="0" x2="18" y2="0"/><line x1="0" y1="-18" x2="0" y2="18"/>
      <line x1="-13" y1="-13" x2="13" y2="13"/><line x1="13" y1="-13" x2="-13" y2="13"/>
    </g>
  </g>
  <!-- Top-right spring blossoms -->
  <g transform="translate(1180,20) scale(-1,1)">
    <path d="M0,120 Q75,66 195,20" fill="none" stroke="#16A34A" stroke-width="5" opacity="0.55"/>
    <path d="M28,96 Q12,56 44,44 Q60,78 28,96Z" fill="#4ADE80" opacity="0.72"/>
    <path d="M120,46 Q106,10 140,4 Q150,36 120,46Z" fill="#86EFAC" opacity="0.8"/>
    <g transform="translate(68,78)">
      <circle cx="0" cy="-18" r="14" fill="#F9A8D4"/><circle cx="17" cy="-5" r="14" fill="#F9A8D4"/>
      <circle cx="11" cy="15" r="14" fill="#F9A8D4"/><circle cx="-11" cy="15" r="14" fill="#F9A8D4"/>
      <circle cx="-17" cy="-5" r="14" fill="#F9A8D4"/><circle r="9" fill="#FACC15"/>
    </g>
    <g transform="translate(154,48) scale(0.72)">
      <circle cx="0" cy="-18" r="14" fill="#FBCFE8"/><circle cx="17" cy="-5" r="14" fill="#FBCFE8"/>
      <circle cx="11" cy="15" r="14" fill="#FBCFE8"/><circle cx="-11" cy="15" r="14" fill="#FBCFE8"/>
      <circle cx="-17" cy="-5" r="14" fill="#FBCFE8"/><circle r="9" fill="#F59E0B"/>
    </g>
  </g>
  <!-- Bottom-left summer marigolds & mangoes -->
  <g transform="translate(15,1185) scale(1,-1)">
    <path d="M0,120 Q82,66 198,20" fill="none" stroke="#15803D" stroke-width="5" opacity="0.55"/>
    <path d="M26,96 Q10,56 44,44 Q60,78 26,96Z" fill="#22C55E" opacity="0.72"/>
    <path d="M126,46 Q114,8 148,2 Q158,36 126,46Z" fill="#4ADE80" opacity="0.8"/>
    <g transform="translate(66,76)">
      <circle r="24" fill="#F97316" opacity="0.9"/>
      <circle r="17" fill="#FACC15"/>
      <circle r="9" fill="#EA580C"/>
    </g>
    <g transform="translate(148,46) scale(0.75)">
      <circle r="22" fill="#FB923C"/>
      <circle r="13" fill="#FDE047"/>
    </g>
  </g>
  <!-- Bottom-right autumn/monsoon leaves & droplets -->
  <g transform="translate(1185,1185) scale(-1,-1)">
    <path d="M0,120 Q82,66 198,20" fill="none" stroke="#EA580C" stroke-width="5" opacity="0.55"/>
    <path d="M36,92 Q12,48 48,30 Q74,66 36,92Z" fill="#F97316" opacity="0.8"/>
    <path d="M98,64 Q82,20 118,8 Q138,44 98,64Z" fill="#FACC15" opacity="0.85"/>
    <path d="M156,34 Q148,2 178,0 Q186,28 156,34Z" fill="#EF4444" opacity="0.7"/>
    <path d="M46,162 C36,144 36,132 46,126 C56,132 56,144 46,162Z" fill="#38BDF8" opacity="0.75"/>
  </g>
  <rect x="34" y="34" width="1132" height="1132" rx="48" fill="none" stroke="#E7DEC8" stroke-width="3"/>
  <rect width="1200" height="1200" filter="url(#pGrain)"/>
</svg>
"""

# ---------------------------------------------------------------------------
# P16 — Bauhaus Pastel Geometric Border SVG
# ---------------------------------------------------------------------------
BAUHAUS_BG_SVG = """
<svg viewBox="0 0 1200 1200" width="1200" height="1200" xmlns="http://www.w3.org/2000/svg">
  <defs>
    <filter id="bGrain">
      <feTurbulence type="fractalNoise" baseFrequency="0.75" numOctaves="2"/>
      <feColorMatrix type="matrix" values="0 0 0 0 0.4  0 0 0 0 0.35  0 0 0 0 0.3  0 0 0 0.035 0"/>
    </filter>
  </defs>
  <rect width="1200" height="1200" fill="#FFFDF7"/>
  <!-- Top-left Bauhaus shapes -->
  <path d="M0,0 L165,0 A165,165 0 0 1 0,165 Z" fill="#0D2B6B"/>
  <circle cx="152" cy="48" r="24" fill="#FACC15"/>
  <polygon points="0,165 82,165 0,255" fill="#F97316"/>
  <circle cx="48" cy="272" r="10" fill="#0EA5E9"/>
  <!-- Top-right Bauhaus shapes -->
  <path d="M1200,0 L1035,0 A165,165 0 0 0 1200,165 Z" fill="#F97316"/>
  <path d="M1050,0 A70,70 0 0 0 1120,70 L1120,0 Z" fill="#FACC15"/>
  <rect x="1152" y="185" width="48" height="48" fill="#16A34A"/>
  <circle cx="1142" cy="262" r="11" fill="#0D2B6B"/>
  <!-- Bottom-left Bauhaus shapes -->
  <path d="M0,1200 L0,1040 A160,160 0 0 1 160,1200 Z" fill="#0EA5E9"/>
  <rect x="0" y="965" width="52" height="52" fill="#FACC15"/>
  <circle cx="182" cy="1165" r="20" fill="#F97316"/>
  <!-- Bottom-right Bauhaus shapes -->
  <path d="M1200,1200 L1040,1200 A160,160 0 0 1 1200,1040 Z" fill="#16A34A"/>
  <polygon points="1032,1200 960,1200 1032,1132" fill="#0D2B6B"/>
  <circle cx="1158" cy="998" r="22" fill="#FACC15"/>
  <!-- Mid edge minimalist accents -->
  <path d="M0,530 A50,50 0 0 1 0,630 Z" fill="#FBCFE8"/>
  <path d="M1200,530 A50,50 0 0 0 1200,630 Z" fill="#BAE6FD"/>
  <rect width="1200" height="1200" filter="url(#bGrain)"/>
</svg>
"""

# ---------------------------------------------------------------------------
# P06 — Magic Words Cute Icons (viewBox 0 0 64 64)
# ---------------------------------------------------------------------------
MAGIC_ICONS = {
    "Please": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#FFF7ED"/><path d="M24 44 L24 26 Q24 20 29 22 L32 30 L35 22 Q40 20 40 26 L40 44Z" fill="#FDBA74" stroke="#EA580C" stroke-width="3" stroke-linejoin="round"/><path d="M32 14l2 5 5 1-4 3 1 5-4-3-4 3 1-5-4-3 5-1z" fill="#FACC15"/></svg>',
    "Thank You": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#FEF2F2"/><path d="M32 49 C16 38 14 25 22 19 C28 15 32 22 32 22 C32 22 36 15 42 19 C50 25 48 38 32 49Z" fill="#F43F5E"/><circle cx="24" cy="24" r="3" fill="#FFF" opacity="0.7"/></svg>',
    "Sorry": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#F0F9FF"/><circle cx="32" cy="34" r="19" fill="#FDE68A" stroke="#D97706" stroke-width="2.5"/><circle cx="25" cy="30" r="2.6" fill="#78350F"/><circle cx="39" cy="30" r="2.6" fill="#78350F"/><path d="M26 42 Q32 37 38 42" fill="none" stroke="#78350F" stroke-width="2.8" stroke-linecap="round"/><path d="M21 36 C19 40 19 43 21 44 C23 43 23 40 21 36Z" fill="#38BDF8"/></svg>',
    "Excuse Me": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#F0FDF4"/><path d="M20 44 L20 30 Q20 27 23 27 Q26 27 26 30 L26 22 Q26 19 29 19 Q32 19 32 22 L32 26 L34 26 Q38 26 38 30 L38 42 Q38 48 29 48 Q20 48 20 44Z" fill="#86EFAC" stroke="#16A34A" stroke-width="2.6"/><path d="M44 18 L48 14 M48 26 L53 25 M43 34 L47 37" stroke="#F97316" stroke-width="3" stroke-linecap="round"/></svg>',
    "May I?": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#EFF6FF"/><path d="M24 23 C24 15 40 15 40 24 C40 31 32 31 32 38" fill="none" stroke="#0D2B6B" stroke-width="6" stroke-linecap="round"/><circle cx="32" cy="46" r="4" fill="#F97316"/></svg>',
    "Welcome": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#FEFCE8"/><circle cx="32" cy="32" r="19" fill="#FACC15" stroke="#CA8A04" stroke-width="2.4"/><circle cx="25" cy="28" r="2.8" fill="#713F12"/><circle cx="39" cy="28" r="2.8" fill="#713F12"/><path d="M23 36 Q32 45 41 36" fill="none" stroke="#713F12" stroke-width="3.2" stroke-linecap="round"/></svg>',
    "Namaste": '<svg viewBox="0 0 64 64"><circle cx="32" cy="32" r="28" fill="#FAF5FF"/><path d="M31 15 L20 39 L29 45 L31 45 Z" fill="#FDBA74" stroke="#C2410C" stroke-width="2.4" stroke-linejoin="round"/><path d="M33 15 L44 39 L35 45 L33 45 Z" fill="#FDBA74" stroke="#C2410C" stroke-width="2.4" stroke-linejoin="round"/><path d="M24 46 L40 46 L42 52 L22 52 Z" fill="#9333EA"/><circle cx="32" cy="11" r="2.5" fill="#FACC15"/><path d="M18 18 L14 14 M46 18 L50 14" stroke="#FACC15" stroke-width="3" stroke-linecap="round"/></svg>',
}

# ---------------------------------------------------------------------------
# P07 — Opposites World (8 crisp colorful mini-scenes, viewBox 0 0 180 105)
# ---------------------------------------------------------------------------
OPPOSITE_SCENES = {
    "up_down": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#DBEAFE"/><path d="M45 16 L66 42 L53 42 L53 72 L37 72 L37 42 L24 42Z" fill="#0D2B6B"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#FFEDD5"/><path d="M45 74 L66 48 L53 48 L53 18 L37 18 L37 48 L24 48Z" fill="#F97316"/></svg>',
    ),
    "hot_cold": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#FEF3C7"/><circle cx="45" cy="45" r="20" fill="#F97316"/><g stroke="#FACC15" stroke-width="5" stroke-linecap="round"><line x1="45" y1="12" x2="45" y2="19"/><line x1="45" y1="71" x2="45" y2="78"/><line x1="12" y1="45" x2="19" y2="45"/><line x1="71" y1="45" x2="78" y2="45"/><line x1="22" y1="22" x2="27" y2="27"/><line x1="63" y1="63" x2="68" y2="68"/><line x1="68" y1="22" x2="63" y2="27"/><line x1="27" y1="63" x2="22" y2="68"/></g></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#E0F2FE"/><g stroke="#0EA5E9" stroke-width="5" stroke-linecap="round"><line x1="45" y1="14" x2="45" y2="76"/><line x1="14" y1="45" x2="76" y2="45"/><line x1="23" y1="23" x2="67" y2="67"/><line x1="67" y1="23" x2="23" y2="67"/></g><circle cx="45" cy="45" r="9" fill="#0284C7"/></svg>',
    ),
    "fast_slow": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#DCFCE7"/><path d="M18 52 L28 32 L58 32 L72 46 L76 58 L14 58Z" fill="#EF4444"/><rect x="31" y="36" width="22" height="12" rx="3" fill="#BAE6FD"/><circle cx="28" cy="60" r="8" fill="#1E293B"/><circle cx="62" cy="60" r="8" fill="#1E293B"/><path d="M8 38 L22 38 M6 46 L18 46" stroke="#16A34A" stroke-width="4" stroke-linecap="round"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#F3E8FF"/><ellipse cx="44" cy="54" rx="26" ry="18" fill="#16A34A"/><path d="M22 54 Q44 26 66 54" fill="#15803D"/><circle cx="72" cy="50" r="9" fill="#4ADE80"/><circle cx="75" cy="48" r="2" fill="#1E293B"/><rect x="28" y="66" width="9" height="8" rx="3" fill="#4ADE80"/><rect x="52" y="66" width="9" height="8" rx="3" fill="#4ADE80"/></svg>',
    ),
    "day_night": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#BAE6FD"/><circle cx="45" cy="46" r="22" fill="#FACC15"/><path d="M16 66 Q26 52 44 58 Q56 48 70 60 Q76 68 68 72 L20 72 Z" fill="#FFFFFF"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#0D2B6B"/><path d="M52 24 A22 22 0 1 0 66 60 A16 16 0 1 1 52 24Z" fill="#FDE047"/><circle cx="66" cy="24" r="3.5" fill="#FFF"/><circle cx="24" cy="26" r="2.8" fill="#FFF"/><circle cx="72" cy="40" r="2.5" fill="#FDE047"/></svg>',
    ),
    "open_close": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#DCFCE7"/><rect x="22" y="16" width="46" height="58" rx="6" fill="#0EA5E9"/><polygon points="22,16 44,24 44,78 22,74" fill="#F59E0B"/><circle cx="38" cy="50" r="3.5" fill="#FEF3C7"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#FEE2E2"/><rect x="22" y="16" width="46" height="58" rx="6" fill="#B45309"/><rect x="28" y="23" width="34" height="22" rx="3" fill="#D97706"/><circle cx="58" cy="48" r="4" fill="#FACC15"/></svg>',
    ),
    "full_empty": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#E0F2FE"/><path d="M24 22 L66 22 L60 72 L30 72 Z" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="3.5"/><path d="M26 30 L64 30 L59 70 L31 70 Z" fill="#38BDF8"/><ellipse cx="45" cy="30" rx="19" ry="4" fill="#7DD3FC"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#F1F5F9"/><path d="M24 22 L66 22 L60 72 L30 72 Z" fill="#FFFFFF" stroke="#64748B" stroke-width="3.5"/><ellipse cx="45" cy="22" rx="21" ry="4.5" fill="#E2E8F0" stroke="#64748B" stroke-width="2.5"/></svg>',
    ),
    "heavy_light": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#E2E8F0"/><path d="M32 32 Q45 14 58 32" fill="none" stroke="#0D2B6B" stroke-width="7"/><polygon points="22,34 68,34 74,72 16,72" fill="#1E293B"/><path d="M28 42 L62 42" stroke="#475569" stroke-width="3"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#FCE7F3"/><path d="M24 68 C22 44 46 22 68 18 C64 42 46 60 24 68Z" fill="#EC4899"/><path d="M24 68 L60 26" stroke="#FDF2F8" stroke-width="3" stroke-linecap="round"/></svg>',
    ),
    "wet_dry": (
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#DBEAFE"/><path d="M45 14 C24 44 22 58 32 68 C40 76 50 76 58 68 C68 58 66 44 45 14Z" fill="#0EA5E9"/><path d="M34 52 Q36 62 44 64" fill="none" stroke="#E0F2FE" stroke-width="4" stroke-linecap="round"/></svg>',
        '<svg viewBox="0 0 90 90"><rect x="4" y="4" width="82" height="82" rx="22" fill="#FEF9C3"/><rect x="20" y="22" width="50" height="46" rx="10" fill="#F97316"/><path d="M20 56 L70 56" stroke="#FEF08A" stroke-width="5"/><line x1="28" y1="68" x2="28" y2="75" stroke="#EA580C" stroke-width="3.5" stroke-linecap="round"/><line x1="40" y1="68" x2="40" y2="75" stroke="#EA580C" stroke-width="3.5" stroke-linecap="round"/><line x1="52" y1="68" x2="52" y2="75" stroke="#EA580C" stroke-width="3.5" stroke-linecap="round"/><line x1="62" y1="68" x2="62" y2="75" stroke="#EA580C" stroke-width="3.5" stroke-linecap="round"/></svg>',
    ),
}

# ---------------------------------------------------------------------------
# P09 — My Feelings (8 charming expressive face medallions, viewBox 0 0 120 120)
# ---------------------------------------------------------------------------
def _face_base(bg: str, cheek: str, body: str) -> str:
    return (
        f'<circle cx="60" cy="60" r="54" fill="{bg}"/>'
        f'<circle cx="60" cy="62" r="40" fill="{body}"/>'
        f'<ellipse cx="38" cy="68" rx="8" ry="5" fill="{cheek}" opacity="0.65"/>'
        f'<ellipse cx="82" cy="68" rx="8" ry="5" fill="{cheek}" opacity="0.65"/>'
    )

FEELING_FACES = {
    "Happy": f'<svg viewBox="0 0 120 120">{_face_base("#FEF9C3","#FCA5A5","#FACC15")}<circle cx="46" cy="54" r="5" fill="#422006"/><circle cx="74" cy="54" r="5" fill="#422006"/><circle cx="44" cy="52" r="1.8" fill="#FFF"/><circle cx="72" cy="52" r="1.8" fill="#FFF"/><path d="M40 69 Q60 90 80 69" fill="none" stroke="#422006" stroke-width="5.5" stroke-linecap="round"/></svg>',
    "Sad": f'<svg viewBox="0 0 120 120">{_face_base("#E0F2FE","#FBCFE8","#93C5FD")}<circle cx="46" cy="54" r="4.8" fill="#1E3A8A"/><circle cx="74" cy="54" r="4.8" fill="#1E3A8A"/><path d="M42 80 Q60 66 78 80" fill="none" stroke="#1E3A8A" stroke-width="5" stroke-linecap="round"/><path d="M36 62 C32 70 32 76 36 78 C40 76 40 70 36 62Z" fill="#0EA5E9"/></svg>',
    "Angry": f'<svg viewBox="0 0 120 120">{_face_base("#FEE2E2","#EF4444","#FB923C")}<line x1="36" y1="45" x2="54" y2="53" stroke="#7F1D1D" stroke-width="5" stroke-linecap="round"/><line x1="84" y1="45" x2="66" y2="53" stroke="#7F1D1D" stroke-width="5" stroke-linecap="round"/><circle cx="46" cy="58" r="4.5" fill="#7F1D1D"/><circle cx="74" cy="58" r="4.5" fill="#7F1D1D"/><path d="M44 80 Q60 70 76 80" fill="none" stroke="#7F1D1D" stroke-width="5" stroke-linecap="round"/></svg>',
    "Excited": f'<svg viewBox="0 0 120 120">{_face_base("#FFEDD5","#FB7185","#FDE047")}<path d="M40 50 l4 8 8 1 -6 6 2 8 -8 -4 -8 4 2 -8 -6 -6 8 -1z" fill="#F97316"/><path d="M80 50 l4 8 8 1 -6 6 2 8 -8 -4 -8 4 2 -8 -6 -6 8 -1z" fill="#F97316"/><path d="M42 70 Q60 92 78 70 Z" fill="#EF4444" stroke="#7C2D12" stroke-width="3"/></svg>',
    "Scared": f'<svg viewBox="0 0 120 120">{_face_base("#F3E8FF","#E9D5FF","#C4B5FD")}<circle cx="46" cy="54" r="8" fill="#FFF" stroke="#4C1D95" stroke-width="2.5"/><circle cx="74" cy="54" r="8" fill="#FFF" stroke="#4C1D95" stroke-width="2.5"/><circle cx="46" cy="55" r="3.6" fill="#4C1D95"/><circle cx="74" cy="55" r="3.6" fill="#4C1D95"/><ellipse cx="60" cy="78" rx="10" ry="12" fill="#4C1D95"/></svg>',
    "Calm": f'<svg viewBox="0 0 120 120">{_face_base("#DCFCE7","#FBCFE8","#86EFAC")}<path d="M38 56 Q46 62 54 56" fill="none" stroke="#14532D" stroke-width="4.5" stroke-linecap="round"/><path d="M66 56 Q74 62 82 56" fill="none" stroke="#14532D" stroke-width="4.5" stroke-linecap="round"/><path d="M46 73 Q60 82 74 73" fill="none" stroke="#14532D" stroke-width="4.5" stroke-linecap="round"/></svg>',
    "Proud": f'<svg viewBox="0 0 120 120">{_face_base("#FCE7F3","#F472B6","#FDBA74")}<path d="M39 54 Q46 47 53 54" fill="none" stroke="#7C2D12" stroke-width="4.8" stroke-linecap="round"/><path d="M67 54 Q74 47 81 54" fill="none" stroke="#7C2D12" stroke-width="4.8" stroke-linecap="round"/><path d="M42 71 Q60 85 78 71" fill="none" stroke="#7C2D12" stroke-width="5" stroke-linecap="round"/><path d="M60 12l4 9 10 1-7 7 2 10-9-5-9 5 2-10-7-7 10-1z" fill="#FACC15"/></svg>',
    "Shy": f'<svg viewBox="0 0 120 120">{_face_base("#FFF1F2","#F43F5E","#FDE68A")}<circle cx="48" cy="56" r="4.5" fill="#78350F"/><circle cx="76" cy="56" r="4.5" fill="#78350F"/><path d="M50 74 Q60 80 70 74" fill="none" stroke="#78350F" stroke-width="4.5" stroke-linecap="round"/></svg>',
}

# ---------------------------------------------------------------------------
# P11 — 7 Community Helpers Portrait Medallions (viewBox 0 0 130 130)
# ---------------------------------------------------------------------------
def _person_base(bg: str, skin: str, hair: str, shirt: str, extra: str = "") -> str:
    return (
        f'<svg viewBox="0 0 130 130">'
        f'<circle cx="65" cy="65" r="61" fill="{bg}" stroke="#FFFFFF" stroke-width="6"/>'
        f'<path d="M24 118 Q24 84 65 84 Q106 84 106 118 Z" fill="{shirt}"/>'
        f'<circle cx="65" cy="57" r="24" fill="{skin}"/>'
        f'<path d="M41 55 Q42 30 65 30 Q88 30 89 55 Q82 40 65 40 Q48 40 41 55Z" fill="{hair}"/>'
        f'<circle cx="56" cy="57" r="3" fill="#1E293B"/><circle cx="74" cy="57" r="3" fill="#1E293B"/>'
        f'<path d="M57 67 Q65 74 73 67" fill="none" stroke="#7C2D12" stroke-width="3" stroke-linecap="round"/>'
        f'{extra}</svg>'
    )

HELPER_PORTRAITS = {
    "Doctor": _person_base(
        "#DBEAFE", "#F4C29F", "#1E293B", "#FFFFFF",
        '<path d="M44 88 Q44 106 65 106 Q86 106 86 88" fill="none" stroke="#0D2B6B" stroke-width="5"/>'
        '<circle cx="65" cy="110" r="6" fill="#94A3B8" stroke="#0D2B6B" stroke-width="2.5"/>'
        '<rect x="52" y="18" width="26" height="14" rx="4" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.5"/>'
        '<path d="M65 21 v8 M61 25 h8" stroke="#EF4444" stroke-width="3.2" stroke-linecap="round"/>'
    ),
    "Teacher": _person_base(
        "#FEF3C7", "#EBB088", "#3B2114", "#0D2B6B",
        '<rect x="44" y="51" width="16" height="12" rx="4" fill="none" stroke="#0D2B6B" stroke-width="2.8"/>'
        '<rect x="70" y="51" width="16" height="12" rx="4" fill="none" stroke="#0D2B6B" stroke-width="2.8"/>'
        '<line x1="60" y1="57" x2="70" y2="57" stroke="#0D2B6B" stroke-width="2.8"/>'
        '<rect x="42" y="96" width="46" height="22" rx="3" fill="#F97316"/>'
        '<line x1="65" y1="96" x2="65" y2="118" stroke="#FFF" stroke-width="3"/>'
    ),
    "Firefighter": _person_base(
        "#FEE2E2", "#F1BE98", "#451A03", "#DC2626",
        '<path d="M33 44 Q35 16 65 16 Q95 16 97 44 Z" fill="#EF4444"/>'
        '<rect x="28" y="41" width="74" height="8" rx="4" fill="#B91C1C"/>'
        '<circle cx="65" cy="30" r="8" fill="#FACC15"/>'
        '<rect x="34" y="96" width="62" height="7" fill="#FACC15"/>'
    ),
    "Police": _person_base(
        "#E0E7FF", "#E5AC84", "#1E293B", "#1E3A8A",
        '<path d="M36 42 L44 20 L86 20 L94 42 Z" fill="#1E3A8A"/>'
        '<rect x="35" y="40" width="60" height="7" rx="3" fill="#0F172A"/>'
        '<circle cx="65" cy="31" r="6" fill="#FACC15"/>'
        '<polygon points="84,92 87,98 94,99 89,104 90,111 84,107 78,111 79,104 74,99 81,98" fill="#FACC15"/>'
    ),
    "Farmer": _person_base(
        "#DCFCE7", "#DF9D71", "#29180B", "#16A34A",
        '<ellipse cx="65" cy="38" rx="44" ry="10" fill="#FACC15"/>'
        '<path d="M40 38 Q42 15 65 15 Q88 15 90 38 Z" fill="#EAB308"/>'
        '<rect x="44" y="29" width="42" height="6" fill="#DC2626"/>'
        '<rect x="46" y="88" width="10" height="30" fill="#1D4ED8"/>'
        '<rect x="74" y="88" width="10" height="30" fill="#1D4ED8"/>'
    ),
    "Chef": _person_base(
        "#FFEDD5", "#F4C29F", "#3B2114", "#FFFFFF",
        '<circle cx="46" cy="24" r="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="2"/>'
        '<circle cx="65" cy="18" r="16" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="2"/>'
        '<circle cx="84" cy="24" r="14" fill="#FFFFFF" stroke="#E2E8F0" stroke-width="2"/>'
        '<rect x="42" y="27" width="46" height="16" fill="#FFFFFF"/>'
        '<rect x="48" y="84" width="34" height="8" rx="3" fill="#EF4444"/>'
    ),
    "Postman": _person_base(
        "#E0F2FE", "#E8AE87", "#29180B", "#0284C7",
        '<path d="M38 40 L44 22 L86 22 L92 40 Z" fill="#0369A1"/>'
        '<rect x="34" y="38" width="62" height="7" rx="3" fill="#0C4A6E"/>'
        '<rect x="44" y="96" width="42" height="24" rx="4" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="2.5"/>'
        '<path d="M44 98 L65 112 L86 98" fill="none" stroke="#EF4444" stroke-width="2.8"/>'
    ),
}

# ---------------------------------------------------------------------------
# P13 — Healthy Food vs Junk Food (12 charming shaded icons, viewBox 0 0 110 95)
# ---------------------------------------------------------------------------
FOOD_HEALTHY = [
    ("Fruits", '<svg viewBox="0 0 110 95"><circle cx="42" cy="54" r="26" fill="#EF4444"/><path d="M42 29 Q46 16 54 14" stroke="#78350F" stroke-width="5" fill="none" stroke-linecap="round"/><ellipse cx="56" cy="20" rx="11" ry="6" transform="rotate(-24 56 20)" fill="#22C55E"/><ellipse cx="32" cy="45" rx="6" ry="10" transform="rotate(-22 32 45)" fill="#FCA5A5" opacity="0.6"/><path d="M62 72 Q86 72 92 38 Q98 18 82 20 Q72 44 62 72Z" fill="#FACC15"/></svg>'),
    ("Veggies", '<svg viewBox="0 0 110 95"><path d="M30 82 Q24 52 54 22 L66 34 Q36 64 30 82Z" fill="#F97316"/><path d="M54 22 L66 10 M60 28 L76 16 M64 32 L78 30" stroke="#16A34A" stroke-width="5" stroke-linecap="round"/><circle cx="76" cy="60" r="18" fill="#15803D"/><circle cx="64" cy="60" r="13" fill="#22C55E"/><circle cx="88" cy="60" r="13" fill="#22C55E"/><rect x="71" y="68" width="10" height="18" rx="4" fill="#86EFAC"/></svg>'),
    ("Milk", '<svg viewBox="0 0 110 95"><path d="M34 24 L76 24 L70 84 L40 84 Z" fill="#FFFFFF" stroke="#0EA5E9" stroke-width="4"/><path d="M36 38 L74 38 L69 81 L41 81 Z" fill="#E0F2FE"/><ellipse cx="55" cy="38" rx="19" ry="5" fill="#F0F9FF"/><ellipse cx="55" cy="24" rx="21" ry="5" fill="#BAE6FD" stroke="#0EA5E9" stroke-width="3"/></svg>'),
    ("Dal & Roti", '<svg viewBox="0 0 110 95"><ellipse cx="44" cy="60" rx="34" ry="20" fill="#FDE68A" stroke="#D97706" stroke-width="3"/><circle cx="34" cy="54" r="3" fill="#B45309" opacity="0.5"/><circle cx="52" cy="62" r="4" fill="#B45309" opacity="0.5"/><path d="M62 42 Q84 42 96 42 L90 74 Q78 82 66 74 Z" fill="#E2E8F0" stroke="#64748B" stroke-width="2.5"/><ellipse cx="79" cy="42" rx="17" ry="6" fill="#FACC15"/></svg>'),
    ("Nuts", '<svg viewBox="0 0 110 95"><ellipse cx="38" cy="50" rx="18" ry="26" transform="rotate(-18 38 50)" fill="#B45309"/><ellipse cx="34" cy="44" rx="7" ry="12" transform="rotate(-18 34 44)" fill="#D97706" opacity="0.6"/><ellipse cx="74" cy="56" rx="17" ry="23" transform="rotate(24 74 56)" fill="#92400E"/><circle cx="58" cy="30" r="14" fill="#D97706"/><circle cx="54" cy="26" r="5" fill="#FDE68A" opacity="0.55"/></svg>'),
    ("Water", '<svg viewBox="0 0 110 95"><path d="M55 12 C32 42 28 60 39 74 C49 85 61 85 71 74 C82 60 78 42 55 12Z" fill="#0EA5E9"/><path d="M43 56 Q44 68 54 71" fill="none" stroke="#E0F2FE" stroke-width="4.5" stroke-linecap="round"/><circle cx="48" cy="42" r="4" fill="#FFFFFF" opacity="0.65"/></svg>'),
]

FOOD_JUNK = [
    ("Burger", '<svg viewBox="0 0 110 95"><path d="M18 46 Q18 16 55 16 Q92 16 92 46 Z" fill="#F59E0B"/><circle cx="40" cy="28" r="2.5" fill="#FEF3C7"/><circle cx="56" cy="24" r="2.5" fill="#FEF3C7"/><circle cx="70" cy="30" r="2.5" fill="#FEF3C7"/><rect x="16" y="46" width="78" height="8" rx="4" fill="#22C55E"/><rect x="18" y="54" width="74" height="11" rx="5" fill="#78350F"/><polygon points="22,54 88,54 76,65 34,65" fill="#FACC15" opacity="0.8"/><path d="M18 66 L92 66 Q92 80 78 80 L32 80 Q18 80 18 66Z" fill="#D97706"/></svg>'),
    ("Fries", '<svg viewBox="0 0 110 95"><g fill="#FACC15" stroke="#CA8A04" stroke-width="1.8"><rect x="30" y="16" width="10" height="44" rx="3" transform="rotate(-10 35 38)"/><rect x="44" y="10" width="10" height="48" rx="3"/><rect x="58" y="14" width="10" height="46" rx="3" transform="rotate(8 63 37)"/><rect x="70" y="22" width="10" height="40" rx="3" transform="rotate(14 75 42)"/></g><path d="M24 44 L86 44 L76 84 L34 84 Z" fill="#EF4444"/><ellipse cx="55" cy="44" rx="31" ry="6" fill="#DC2626"/></svg>'),
    ("Candy", '<svg viewBox="0 0 110 95"><polygon points="16,32 38,48 16,64" fill="#EC4899"/><polygon points="94,32 72,48 94,64" fill="#EC4899"/><ellipse cx="55" cy="48" rx="24" ry="20" fill="#F472B6"/><path d="M40 34 Q55 48 40 62 M55 29 Q70 48 55 67 M68 33 Q78 48 68 63" fill="none" stroke="#FFFFFF" stroke-width="4"/></svg>'),
    ("Soda", '<svg viewBox="0 0 110 95"><rect x="60" y="8" width="6" height="30" rx="3" transform="rotate(18 63 23)" fill="#F97316"/><path d="M32 30 L78 30 L72 84 L38 84 Z" fill="#EF4444" stroke="#B91C1C" stroke-width="3"/><rect x="28" y="24" width="54" height="9" rx="4" fill="#F1F5F9" stroke="#94A3B8" stroke-width="2"/><rect x="36" y="48" width="38" height="12" fill="#FFFFFF" opacity="0.88"/></svg>'),
    ("Chips", '<svg viewBox="0 0 110 95"><rect x="24" y="16" width="62" height="64" rx="10" fill="#FACC15" stroke="#D97706" stroke-width="3"/><polygon points="24,16 86,16 80,26 30,26" fill="#F97316"/><polygon points="24,80 86,80 80,70 30,70" fill="#F97316"/><ellipse cx="55" cy="49" rx="18" ry="13" fill="#EF4444"/></svg>'),
    ("Donut", '<svg viewBox="0 0 110 95"><circle cx="55" cy="48" r="32" fill="#D97706"/><path d="M23 48 A32 32 0 1 1 87 48 Q78 58 68 48 Q58 60 45 50 Q33 58 23 48Z" fill="#F472B6"/><circle cx="55" cy="48" r="11" fill="#FFF3EC"/><rect x="38" y="28" width="8" height="3.5" rx="1.5" transform="rotate(-20 42 30)" fill="#FACC15"/><rect x="64" y="32" width="8" height="3.5" rx="1.5" transform="rotate(30 68 34)" fill="#38BDF8"/><rect x="52" y="23" width="8" height="3.5" rx="1.5" transform="rotate(10 56 25)" fill="#4ADE80"/></svg>'),
]

# ---------------------------------------------------------------------------
# P14 — Life Cycle of a Butterfly (4 lush storybook stage circles)
# ---------------------------------------------------------------------------
BUTTERFLY_STAGES = [
    ("1. Egg", "Tiny eggs on a green leaf", '<svg viewBox="0 0 180 180"><circle cx="90" cy="90" r="84" fill="#F0FDF4" stroke="#86EFAC" stroke-width="6"/><path d="M24 114 Q62 34 156 54 Q138 142 24 114Z" fill="#22C55E"/><path d="M36 106 Q92 84 148 58" fill="none" stroke="#86EFAC" stroke-width="4" stroke-linecap="round"/><ellipse cx="78" cy="78" rx="15" ry="11" fill="#FFFBEB" stroke="#EAB308" stroke-width="2.5"/><ellipse cx="108" cy="70" rx="13" ry="10" fill="#FEF9C3" stroke="#EAB308" stroke-width="2.5"/><ellipse cx="98" cy="94" rx="12" ry="9" fill="#FFFBEB" stroke="#EAB308" stroke-width="2.5"/></svg>'),
    ("2. Caterpillar", "Eats leaves & grows big!", '<svg viewBox="0 0 180 180"><circle cx="90" cy="90" r="84" fill="#FEFCE8" stroke="#FDE047" stroke-width="6"/><path d="M26 124 Q92 140 154 118" fill="none" stroke="#78350F" stroke-width="8" stroke-linecap="round"/><circle cx="48" cy="108" r="18" fill="#4ADE80"/><circle cx="72" cy="98" r="20" fill="#22C55E"/><circle cx="98" cy="102" r="20" fill="#4ADE80"/><circle cx="126" cy="92" r="24" fill="#16A34A"/><circle cx="134" cy="86" r="4.5" fill="#1E293B"/><circle cx="136" cy="84" r="1.5" fill="#FFF"/><path d="M126 98 Q134 105 142 98" fill="none" stroke="#14532D" stroke-width="3" stroke-linecap="round"/><path d="M122 69 L116 52 M136 69 L144 52" stroke="#14532D" stroke-width="3.5" stroke-linecap="round"/><circle cx="116" cy="52" r="4" fill="#FACC15"/><circle cx="144" cy="52" r="4" fill="#FACC15"/></svg>'),
    ("3. Chrysalis", "Rests safely inside", '<svg viewBox="0 0 180 180"><circle cx="90" cy="90" r="84" fill="#EFF6FF" stroke="#93C5FD" stroke-width="6"/><path d="M28 50 Q92 38 154 58" fill="none" stroke="#78350F" stroke-width="10" stroke-linecap="round"/><path d="M52 44 Q42 18 76 16 Q72 42 52 44Z" fill="#22C55E"/><line x1="94" y1="45" x2="94" y2="66" stroke="#A16207" stroke-width="4"/><path d="M94 64 C66 76 62 118 94 148 C126 118 122 76 94 64Z" fill="#34D399" stroke="#059669" stroke-width="4"/><path d="M74 96 Q94 104 114 96 M76 118 Q94 125 112 118" fill="none" stroke="#A7F3D0" stroke-width="3.5"/><circle cx="84" cy="84" r="3" fill="#FACC15"/><circle cx="104" cy="84" r="3" fill="#FACC15"/></svg>'),
    ("4. Butterfly", "Flies free & colorful!", '<svg viewBox="0 0 180 180"><circle cx="90" cy="90" r="84" fill="#FFF7ED" stroke="#FDBA74" stroke-width="6"/><ellipse cx="56" cy="70" rx="34" ry="26" transform="rotate(-24 56 70)" fill="#F97316"/><ellipse cx="124" cy="70" rx="34" ry="26" transform="rotate(24 124 70)" fill="#F97316"/><ellipse cx="62" cy="112" rx="26" ry="20" transform="rotate(24 62 112)" fill="#FACC15"/><ellipse cx="118" cy="112" rx="26" ry="20" transform="rotate(-24 118 112)" fill="#FACC15"/><circle cx="50" cy="64" r="9" fill="#FEF08A"/><circle cx="130" cy="64" r="9" fill="#FEF08A"/><circle cx="62" cy="112" r="7" fill="#0EA5E9"/><circle cx="118" cy="112" r="7" fill="#0EA5E9"/><rect x="84" y="54" width="12" height="68" rx="6" fill="#0D2B6B"/><circle cx="90" cy="48" r="9" fill="#0D2B6B"/><path d="M86 42 Q76 26 68 28 M94 42 Q104 26 112 28" fill="none" stroke="#0D2B6B" stroke-width="3.5" stroke-linecap="round"/><circle cx="68" cy="28" r="3.5" fill="#F97316"/><circle cx="112" cy="28" r="3.5" fill="#F97316"/></svg>'),
]

# ---------------------------------------------------------------------------
# P15 — Action Words / Verbs (8 energetic colorful icons, viewBox 0 0 110 110)
# ---------------------------------------------------------------------------
def _kid_action(bg: str, color: str, body_svg: str) -> str:
    return f'<svg viewBox="0 0 110 110"><circle cx="55" cy="55" r="50" fill="{bg}"/>{body_svg}</svg>'

ACTION_ICONS = {
    "Jump": _kid_action("#FEF3C7", "#F97316", '<circle cx="55" cy="27" r="11.5" fill="#F4C29F"/><path d="M43.5 26 C43.5 14 66.5 14 66.5 26 C62 21 48 21 43.5 26Z" fill="#1E293B"/><circle cx="51" cy="27" r="1.6" fill="#1E293B"/><circle cx="59" cy="27" r="1.6" fill="#1E293B"/><path d="M51.5 31.5 Q55 34.5 58.5 31.5" fill="none" stroke="#7C2D12" stroke-width="1.8" stroke-linecap="round"/><path d="M55 39 L55 64" stroke="#F97316" stroke-width="11" stroke-linecap="round"/><path d="M55 43 L34 27 M55 43 L76 27" stroke="#F97316" stroke-width="8" stroke-linecap="round"/><path d="M55 62 L38 78 M55 62 L72 78" stroke="#0D2B6B" stroke-width="8" stroke-linecap="round"/><path d="M36 90 L74 90" stroke="#F59E0B" stroke-width="4" stroke-dasharray="6 5" stroke-linecap="round"/>'),
    "Clap": _kid_action("#FCE7F3", "#EC4899", '<path d="M48 76 L32 42 Q30 36 36 36 Q40 36 44 46 L52 66Z" fill="#FDBA74" stroke="#C2410C" stroke-width="3"/><path d="M62 76 L78 42 Q80 36 74 36 Q70 36 66 46 L58 66Z" fill="#FDBA74" stroke="#C2410C" stroke-width="3"/><path d="M55 20 L55 32 M36 24 L42 32 M74 24 L68 32" stroke="#EC4899" stroke-width="4" stroke-linecap="round"/>'),
    "Read": _kid_action("#DBEAFE", "#0EA5E9", '<path d="M18 32 Q36 24 55 36 Q74 24 92 32 L92 78 Q74 70 55 82 Q36 70 18 78 Z" fill="#FFFFFF" stroke="#0D2B6B" stroke-width="4" stroke-linejoin="round"/><line x1="55" y1="36" x2="55" y2="82" stroke="#0D2B6B" stroke-width="3.5"/><path d="M27 44 L46 46 M27 56 L46 58 M64 46 L83 44 M64 58 L83 56" stroke="#0EA5E9" stroke-width="4" stroke-linecap="round"/>'),
    "Sing": _kid_action("#F3E8FF", "#9333EA", '<rect x="30" y="54" width="12" height="32" rx="6" transform="rotate(-24 36 70)" fill="#334155"/><circle cx="28" cy="48" r="11" fill="#9333EA"/><path d="M58 58 L58 28 L82 22 L82 52" fill="none" stroke="#F97316" stroke-width="6" stroke-linejoin="round"/><circle cx="51" cy="60" r="8" fill="#F97316"/><circle cx="75" cy="54" r="8" fill="#F97316"/>'),
    "Hop": _kid_action("#DCFCE7", "#16A34A", '<circle cx="56" cy="27" r="11.5" fill="#F4C29F"/><path d="M44.5 26 C44.5 14 67.5 14 67.5 26 C63 21 49 21 44.5 26Z" fill="#3B2114"/><circle cx="52" cy="27" r="1.6" fill="#1E293B"/><circle cx="60" cy="27" r="1.6" fill="#1E293B"/><path d="M52.5 31.5 Q56 34.5 59.5 31.5" fill="none" stroke="#7C2D12" stroke-width="1.8" stroke-linecap="round"/><path d="M56 39 L52 63" stroke="#16A34A" stroke-width="11" stroke-linecap="round"/><path d="M54 44 L34 38 M54 44 L76 34" stroke="#16A34A" stroke-width="8" stroke-linecap="round"/><path d="M52 62 L52 88" stroke="#0D2B6B" stroke-width="8" stroke-linecap="round"/><path d="M52 62 L76 68 L68 82" fill="none" stroke="#0D2B6B" stroke-width="8" stroke-linecap="round" stroke-linejoin="round"/>'),
    "Smile": _kid_action("#FEF9C3", "#CA8A04", '<circle cx="55" cy="55" r="32" fill="#FACC15"/><circle cx="44" cy="48" r="4.5" fill="#422006"/><circle cx="66" cy="48" r="4.5" fill="#422006"/><ellipse cx="36" cy="60" rx="6" ry="3.5" fill="#F97316" opacity="0.5"/><ellipse cx="74" cy="60" rx="6" ry="3.5" fill="#F97316" opacity="0.5"/><path d="M38 62 Q55 80 72 62" fill="none" stroke="#422006" stroke-width="5" stroke-linecap="round"/>'),
    "Run": _kid_action("#FFEDD5", "#EA580C", '<circle cx="66" cy="27" r="11" fill="#F4C29F"/><path d="M55 26 C55 14 77 14 77 26 C73 21 59 21 55 26Z" fill="#1E293B"/><circle cx="63" cy="27" r="1.5" fill="#1E293B"/><circle cx="70" cy="27" r="1.5" fill="#1E293B"/><path d="M63 31.5 Q66.5 34 70 31.5" fill="none" stroke="#7C2D12" stroke-width="1.7" stroke-linecap="round"/><path d="M60 38 L48 60" stroke="#EF4444" stroke-width="11" stroke-linecap="round"/><path d="M56 43 L78 45 M56 43 L34 49" stroke="#EF4444" stroke-width="7.5" stroke-linecap="round"/><path d="M48 60 L72 78 M48 60 L26 78" stroke="#0D2B6B" stroke-width="7.5" stroke-linecap="round"/><path d="M16 42 L28 42 M12 52 L24 52" stroke="#F97316" stroke-width="4" stroke-linecap="round"/>'),
    "Dance": _kid_action("#E0F2FE", "#0284C7", '<circle cx="55" cy="26" r="11" fill="#F4C29F"/><path d="M44 25 C44 13 66 13 66 25 C62 20 48 20 44 25Z" fill="#3B2114"/><circle cx="51" cy="26" r="1.5" fill="#1E293B"/><circle cx="59" cy="26" r="1.5" fill="#1E293B"/><path d="M51.5 30.5 Q55 33.5 58.5 30.5" fill="none" stroke="#7C2D12" stroke-width="1.7" stroke-linecap="round"/><path d="M55 37 L42 66 L68 66 Z" fill="#EC4899"/><path d="M52 41 L28 25 M58 41 L82 29" stroke="#EC4899" stroke-width="7.5" stroke-linecap="round"/><path d="M47 66 L36 86 M63 66 L76 84" stroke="#0D2B6B" stroke-width="7.5" stroke-linecap="round"/><path d="M22 60 l4 8 8 1 -6 6 2 8 -8-4 -8 4 2-8 -6-6 8-1z" fill="#FACC15" transform="scale(0.6) translate(12,30)"/>'),
}

# ---------------------------------------------------------------------------
# P16 — 6 Shaded 3D Geometric Shapes (viewBox 0 0 110 96)
# ---------------------------------------------------------------------------
SHAPES_3D = [
    ("Cube", "Dice • Gift Box", '<svg viewBox="0 0 110 96"><polygon points="55,10 92,30 55,50 18,30" fill="#60A5FA"/><polygon points="18,30 55,50 55,88 18,68" fill="#2563EB"/><polygon points="92,30 55,50 55,88 92,68" fill="#1D4ED8"/></svg>'),
    ("Sphere", "Ball • Globe", '<svg viewBox="0 0 110 96"><defs><radialGradient id="sph" cx="35%" cy="32%" r="68%"><stop offset="0%" stop-color="#FDE047"/><stop offset="55%" stop-color="#F97316"/><stop offset="100%" stop-color="#C2410C"/></radialGradient></defs><circle cx="55" cy="48" r="38" fill="url(#sph)"/><ellipse cx="42" cy="34" rx="11" ry="7" transform="rotate(-25 42 34)" fill="#FFF" opacity="0.5"/></svg>'),
    ("Cylinder", "Drum • Can", '<svg viewBox="0 0 110 96"><path d="M22 24 L22 72 A33 13 0 0 0 88 72 L88 24 Z" fill="#16A34A"/><ellipse cx="55" cy="24" rx="33" ry="13" fill="#4ADE80"/><ellipse cx="55" cy="72" rx="33" ry="13" fill="#15803D" opacity="0.3"/></svg>'),
    ("Cone", "Party Hat • Ice Cream", '<svg viewBox="0 0 110 96"><polygon points="55,8 90,74 20,74" fill="#EC4899"/><ellipse cx="55" cy="74" rx="35" ry="12" fill="#BE185D"/><polygon points="55,8 55,86 20,74" fill="#F472B6" opacity="0.45"/></svg>'),
    ("Pyramid", "Tent • Egypt", '<svg viewBox="0 0 110 96"><polygon points="55,8 16,74 58,86" fill="#FACC15"/><polygon points="55,8 58,86 94,68" fill="#CA8A04"/></svg>'),
    ("Cuboid", "Book • Brick", '<svg viewBox="0 0 110 96"><polygon points="28,22 92,36 74,50 10,36" fill="#C084FC"/><polygon points="10,36 74,50 74,80 10,66" fill="#9333EA"/><polygon points="92,36 74,50 74,80 92,66" fill="#6B21A8"/></svg>'),
]

# ---------------------------------------------------------------------------
# P16 — Giant Friendly Analog Clock SVG (viewBox 0 0 420 420)
# ---------------------------------------------------------------------------
def analog_clock_svg(hour: float, minute: float, size: int = 330, mini: bool = False) -> str:
    import math
    cx = cy = 210
    nums = ""
    if not mini:
        for i in range(1, 13):
            ang = math.radians(i * 30 - 90)
            nx = cx + 144 * math.cos(ang)
            ny = cy + 144 * math.sin(ang) + 12
            col = "#0D2B6B" if i % 3 != 0 else "#F97316"
            nums += f'<text x="{nx:.1f}" y="{ny:.1f}" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="34" fill="{col}">{i}</text>'
    ticks = ""
    for i in range(60):
        ang = math.radians(i * 6 - 90)
        r1 = 172 if i % 5 == 0 else 179
        r2 = 188
        sw = 5 if i % 5 == 0 else 2.2
        col = "#0D2B6B" if i % 5 == 0 else "#94A3B8"
        ticks += f'<line x1="{cx+r1*math.cos(ang):.1f}" y1="{cy+r1*math.sin(ang):.1f}" x2="{cx+r2*math.cos(ang):.1f}" y2="{cy+r2*math.sin(ang):.1f}" stroke="{col}" stroke-width="{sw}" stroke-linecap="round"/>'
    m_ang = math.radians(minute * 6 - 90)
    h_ang = math.radians((hour % 12 + minute / 60.0) * 30 - 90)
    mx, my = cx + (112 if not mini else 128) * math.cos(m_ang), cy + (112 if not mini else 128) * math.sin(m_ang)
    hx, hy = cx + (76 if not mini else 86) * math.cos(h_ang), cy + (76 if not mini else 86) * math.sin(h_ang)
    return (
        f'<svg viewBox="0 0 420 420" width="{size}" height="{size}" xmlns="http://www.w3.org/2000/svg">'
        f'<circle cx="{cx}" cy="{cy}" r="204" fill="#FACC15"/>'
        f'<circle cx="{cx}" cy="{cy}" r="192" fill="#FFFFFF"/>'
        f'{ticks}{nums}'
        f'<line x1="{cx}" y1="{cy}" x2="{hx:.1f}" y2="{hy:.1f}" stroke="#F97316" stroke-width="18" stroke-linecap="round"/>'
        f'<line x1="{cx}" y1="{cy}" x2="{mx:.1f}" y2="{my:.1f}" stroke="#0D2B6B" stroke-width="12" stroke-linecap="round"/>'
        f'<circle cx="{cx}" cy="{cy}" r="14" fill="#0D2B6B"/>'
        f'<circle cx="{cx}" cy="{cy}" r="6" fill="#FACC15"/>'
        f'</svg>'
    )
