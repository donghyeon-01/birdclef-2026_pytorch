"""
taxonomy.csv 기준 234종 species <-> idx 매핑.
인덱스는 taxonomy 행 순서로 고정 — 임의 정렬 금지.
"""

# fmt: off
species2idx: dict[str, int] = {
    '1161364': 0,  # Guyalna cuta
    '116570': 1,  # Southern Spectacled Caiman
    '1176823': 2,  # Wrestler Frog
    '1491113': 3,  # Guaraní leaf-litter frog
    '1595929': 4,  # Uruguay Harlequin Frog
    '209233': 5,  # Feral Horse
    '22930': 6,  # Basin White-lipped Frog
    '22956': 7,  # Mustached Frog
    '22961': 8,  # Pointedbelly Frog
    '22967': 9,  # Marbled White-lipped Frog
    '22973': 10,  # Whistling Grass Frog
    '22983': 11,  # Pepper Frog
    '22985': 12,  # Peter's Jungle Frog
    '23150': 13,  # Central Dwarf Frog
    '23154': 14,  # Bahia Dwarf Frog
    '23158': 15,  # Pale-legged Weeping Frog
    '23176': 16,  # Cope's Swamp Froglet
    '23724': 17,  # Waxy Monkey Tree Frog
    '24279': 18,  # Lesser Snouted Tree Frog
    '24285': 19,  # Snouted Tree Frog
    '24287': 20,  # Brown-bordered Snouted Tree Frog
    '24321': 21,  # Mato Grosso Snouted Tree Frog
    '244024': 22,  # Giant Cicada
    '25073': 23,  # Chiasmocleis mehelyi
    '25092': 24,  # Two-colored oval frog
    '25214': 25,  # Muller's Termite Frog
    '326272': 26,  # Weeping Frog
    '41970': 27,  # Jaguar
    '43435': 28,  # Black Howling Monkey
    '47144': 29,  # Domestic Dog
    '47158son01': 30,  # Insect sonotype01
    '47158son02': 31,  # Insect sonotype02
    '47158son03': 32,  # Insect sonotype03
    '47158son04': 33,  # Insect sonotype04
    '47158son05': 34,  # Insect sonotype05
    '47158son06': 35,  # Insect sonotype06
    '47158son07': 36,  # Insect sonotype07
    '47158son08': 37,  # Insect sonotype08
    '47158son09': 38,  # Insect sonotype09
    '47158son10': 39,  # Insect sonotype10
    '47158son11': 40,  # Insect sonotype11
    '47158son12': 41,  # Insect sonotype12
    '47158son13': 42,  # Insect sonotype13
    '47158son14': 43,  # Insect sonotype14
    '47158son15': 44,  # Insect sonotype15
    '47158son16': 45,  # Insect sonotype16
    '47158son17': 46,  # Insect sonotype17
    '47158son18': 47,  # Insect sonotype18
    '47158son19': 48,  # Insect sonotype19
    '47158son20': 49,  # Insect sonotype20
    '47158son21': 50,  # Insect sonotype21
    '47158son22': 51,  # Insect sonotype22
    '47158son23': 52,  # Insect sonotype23
    '47158son24': 53,  # Insect sonotype24
    '47158son25': 54,  # Insect sonotype25
    '476521': 55,  # Cuyaba Dwarf Frog
    '516975': 56,  # Hooded Capuchin
    '517063': 57,  # Southern Orange-legged Leaf Frog
    '555123': 58,  # Usina Tree Frog
    '555145': 59,  # Polka-dot Tree Frog
    '555146': 60,  # Chaco Tree Frog
    '64898': 61,  # Yungas de la Paz Poison Frog
    '65377': 62,  # Lesser Tree Frog
    '65380': 63,  # Dwarf Tree Frog
    '66971': 64,  # Paraguayan Swimming Frog
    '67107': 65,  # Rococo Toad
    '67252': 66,  # Milk Frog
    '70711': 67,  # Cei's White-lipped Frog
    '738183': 68,  # White-coated Titi
    '74113': 69,  # Highland
    '74580': 70,  # Black-tailed Marmoset
    '760266': 71,  # Prionacris erosa
    'ashgre1': 72,  # Ashy-headed Greenlet
    'astcra1': 73,  # Ash-throated Crake
    'bafcur1': 74,  # Bare-faced Curassow
    'baffal1': 75,  # Barred Forest-Falcon
    'banana': 76,  # Bananaquit
    'barant1': 77,  # Barred Antshrike
    'batbel1': 78,  # Bare-throated Bellbird
    'baymac': 79,  # Blue-and-yellow Macaw
    'bbwduc': 80,  # Black-bellied Whistling Duck
    'bcwfin2': 81,  # Black-capped Warbling Finch
    'bkcdon': 82,  # Black-capped Donacobius
    'bkhpar': 83,  # Nanday Parakeet
    'blchaw1': 84,  # Black-collared Hawk
    'blheag1': 85,  # Black Hawk-Eagle
    'blttit1': 86,  # Black-tailed Tityra
    'bncfly': 87,  # Brown-crested Flycatcher
    'bobfly1': 88,  # Boat-billed Flycatcher
    'brcmar1': 89,  # Brown-chested Martin
    'brnowl': 90,  # American Barn Owl
    'bucmot4': 91,  # Amazonian Motmot
    'bucpar': 92,  # Blue-crowned Parakeet
    'bufpar': 93,  # Turquoise-fronted Amazon
    'bunibi1': 94,  # Buff-necked Ibis
    'burowl': 95,  # Burrowing Owl
    'camfli1': 96,  # Campo Flicker
    'chacha1': 97,  # Chaco Chachalaca
    'chbmoc1': 98,  # Chalk-browed Mockingbird
    'chobla1': 99,  # Chopi Blackbird
    'chvcon1': 100,  # Chestnut-vented Conebill
    'cibspi1': 101,  # Cinereous-breasted Spinetail
    'coffal1': 102,  # Collared Forest-Falcon
    'compau': 103,  # Pauraque
    'compot1': 104,  # Common Potoo
    'crbthr1': 105,  # Creamy-bellied Thrush
    'crebec1': 106,  # Crested Becard
    'dwatin1': 107,  # Dwarf Tinamou
    'epaori4': 108,  # Variable Oriole
    'eulfly1': 109,  # Euler's Flycatcher
    'fabwre1': 110,  # Fawn-breasted Wren
    'fepowl': 111,  # Ferruginous Pygmy Owl
    'ficman1': 112,  # Fiery-capped Manakin
    'flawar1': 113,  # Flavescent Warbler
    'fotfly': 114,  # Fork-tailed Flycatcher
    'fusfly1': 115,  # Fuscous Flycatcher
    'gilhum1': 116,  # Gilded Hummingbird
    'giwrai1': 117,  # Giant Wood Rail
    'glteme1': 118,  # Glittering-throated Emerald
    'grasal3': 119,  # Bluish-grey Saltator
    'greani1': 120,  # Greater Ani
    'greant1': 121,  # Great Antshrike
    'greela': 122,  # Greenish Elaenia
    'grekis': 123,  # Great Kiskadee
    'grepot1': 124,  # Great Potoo
    'gretho2': 125,  # Greater Thornbird
    'greyel': 126,  # Greater Yellowlegs
    'grfdov1': 127,  # Grey-fronted Dove
    'grhtan1': 128,  # Grey-headed Tanager
    'gycwor1': 129,  # Grey-cowled Wood Rail
    'horscr1': 130,  # Horned Screamer
    'houspa': 131,  # House Sparrow
    'hyamac1': 132,  # Hyacinth Macaw
    'larela1': 133,  # Large Elaenia
    'lesela1': 134,  # Lesser Elaenia
    'lesgrf1': 135,  # Lesser Grass-Finch
    'limpki': 136,  # Limpkin
    'linwoo1': 137,  # Lineated Woodpecker
    'litcuc2': 138,  # Little Cuckoo
    'litnig1': 139,  # Little Nightjar
    'mabpar': 140,  # Maroon-bellied Parakeet
    'magant1': 141,  # Mato Grosso Antbird
    'magtan2': 142,  # Magpie Tanager
    'masgna1': 143,  # Masked Gnatcatcher
    'nacnig1': 144,  # Nacunda Nighthawk
    'ocecra1': 145,  # Ocellated Crake
    'oliwoo1': 146,  # Olivaceous Woodcreeper
    'orbtro3': 147,  # Orange-backed Troupial
    'orwpar': 148,  # Orange-winged Amazon
    'osprey': 149,  # Osprey
    'pabspi1': 150,  # Pale-breasted Spinetail
    'palhor3': 151,  # Pale-legged Hornero
    'paltan1': 152,  # Palm Tanager
    'phecuc1': 153,  # Pheasant Cuckoo
    'picpig2': 154,  # Picazuro Pigeon
    'pirfly1': 155,  # Piratic Flycatcher
    'plasla1': 156,  # Planalto Slaty Antshrike
    'platyr1': 157,  # Plain Inezia
    'plcjay1': 158,  # Plush-crested Jay
    'pluibi1': 159,  # Plumbeous Ibis
    'purjay1': 160,  # Purplish Jay
    'pvttyr1': 161,  # Pearly-vented Tody-Tyrant
    'ragmac1': 162,  # Red-and-green Macaw
    'rebscy1': 163,  # Red-billed Scythebill
    'recfin1': 164,  # Red-crested Finch
    'redjun': 165,  # Red Junglefowl
    'relser1': 166,  # Red-legged Seriema
    'rinkin1': 167,  # Ringed Kingfisher
    'rivwar1': 168,  # Riverbank Warbler
    'roahaw': 169,  # Roadside Hawk
    'rubthr1': 170,  # Rufous-bellied Thrush
    'rufcac2': 171,  # Rufous Cacholote
    'rufcas2': 172,  # Rufous Casiornis
    'rufgna3': 173,  # Rufous Gnateater
    'rufhor2': 174,  # Rufous Hornero
    'rufnig1': 175,  # Rufous Nightjar
    'ruftho1': 176,  # Rufous-fronted Thornbird
    'ruftof1': 177,  # Rusty-fronted Tody-Flycatcher
    'rumfly1': 178,  # Rusty-margined Flycatcher
    'ruther1': 179,  # Rufescent Tiger Heron
    'rutjac1': 180,  # Rufous-tailed Jacamar
    'sabspa1': 181,  # Saffron-billed Sparrow
    'saffin': 182,  # Saffron Finch
    'saytan1': 183,  # Sayaca Tanager
    'scadov1': 184,  # Scaled Dove
    'schpar1': 185,  # Scaly-headed Parrot
    'scther1': 186,  # Scale-throated Hermit
    'shcfly1': 187,  # Short-crested Flycatcher
    'shshaw': 188,  # Sharp-shinned Hawk
    'shtnig1': 189,  # Short-tailed Nighthawk
    'sibtan2': 190,  # Silver-beaked Tanager
    'smbani': 191,  # Smooth-billed Ani
    'smbtin1': 192,  # Small-billed Tinamou
    'sobcac1': 193,  # Solitary Cacique
    'sobtyr1': 194,  # Southern Beardless Tyrannulet
    'socfly1': 195,  # Social Flycatcher
    'sofspi1': 196,  # Sooty-fronted Spinetail
    'souant1': 197,  # Southern Antpipit
    'soulap1': 198,  # Southern Lapwing
    'souscr1': 199,  # Southern Screamer
    'spbant3': 200,  # Spot-backed Antshrike
    'spispi1': 201,  # Spix's Spinetail
    'sptnig1': 202,  # Spot-tailed Nightjar
    'squcuc1': 203,  # Common Squirrel-Cuckoo
    'stbwoo2': 204,  # Straight-billed Woodcreeper
    'strcuc1': 205,  # Striped Cuckoo
    'strher2': 206,  # Striated Heron
    'strowl1': 207,  # Striped Owl
    'swthum1': 208,  # Swallow-tailed Hummingbird
    'swtman1': 209,  # Swallow-tailed Manakin
    'tattin1': 210,  # Tataupa Tinamou
    'thlwre1': 211,  # Thrush-like Wren
    'toctou1': 212,  # Toco Toucan
    'trokin': 213,  # Tropical Kingbird
    'trsowl': 214,  # Tropical Screech Owl
    'undtin1': 215,  # Undulated Tinamou
    'varant1': 216,  # Variable Antshrike
    'watjac1': 217,  # Wattled Jacana
    'wesfie1': 218,  # Western Fire-eye
    'wfwduc1': 219,  # White-faced Whistling Duck
    'whbant2': 220,  # White-bearded Antshrike
    'whbwar2': 221,  # White-browed Warbler
    'whiwoo1': 222,  # White Woodpecker
    'whlspi1': 223,  # White-lored Spinetail
    'whnjay1': 224,  # White-naped Jay
    'whtdov': 225,  # White-tipped Dove
    'whwpic1': 226,  # White-wedged Piculet
    'y00678': 227,  # Crested Caracara
    'yebcar': 228,  # Yellow-billed Cardinal
    'yebela1': 229,  # Yellow-bellied Elaenia
    'yecmac': 230,  # Golden-collared Macaw
    'yecpar': 231,  # Yellow-chevroned Parakeet
    'yehcar1': 232,  # Yellow-headed Caracara
    'yeofly1': 233,  # Yellow-olive Flatbill
}
# fmt: on

idx2species: dict[int, str] = {v: k for k, v in species2idx.items()}

NUM_CLASSES: int = len(species2idx)
