"""Independent body hardpoints and finish specifications. Positive X is forward."""
from pathlib import Path
import sys
from dataclasses import dataclass
@dataclass(frozen=True)
class Car:
    model:str;folder:str;wb:float;track:float;front:float;back:float;sw:float
    cowl:float;roofFront:float;roofBack:float;roofZ:float;roofY:float;fall:float;curve:float
    color:str;hide:str;alloy:str;hp:int;torque:int;mass:int
cars=[
Car('Asterion_S5','01_Asterion',2.95,1.69,2.4,-2.46,.944,1.11,.332,-1.877,1.806,.729,.018,.17,'A2B6BD','80472E','B3B9BB',282,630,2380),
Car('Vale_V5','02_Vale',2.79,1.65,2.193,-2.214,.916,1.026,.365,-1.624,1.753,.706,.006,.186,'3C8371','DFBE90','C8B895',218,520,2090),
Car('Roam_R6','03_Roam',3.18,1.73,2.551,-2.672,.978,1.148,.486,-2.329,1.927,.806,.002,.124,'284568','A35A32','D8D9D1',261,650,2840),
Car('Brink_C3','04_Brink',2.86,1.718,2.45,-2.395,.956,1.057,.106,-1.198,1.682,.686,.055,.213,'B73422','311E1C','C1B6AC',276,580,2370),
Car('Drift_F4','05_Drift',3.04,1.752,2.407,-2.51,.98,1.125,.549,-2.15,1.893,.791,.009,.139,'E8E4D7','3D4853','939FA2',252,640,2740),
Car('Cirque_T7','06_Cirque',3.09,1.79,2.56,-2.621,1.013,1.175,.693,-2.24,1.879,.812,.008,.096,'89734E','5F4D37','8B8C81',346,780,3260)]
cars.extend([
Car('Regent_L8','07_Regent',3.012,1.704,2.442,-2.531,.976,1.162,.458,-2.033,1.793,.784,.026,.161,'ECECE5','A47857','D8DCE1',530,750,2520),
Car('Dune_G8','08_Dune',2.952,1.73,2.448,-2.531,.992,1.21,.521,-2.201,1.893,.802,.014,.197,'D6D4CC','7E4232','CBD2CE',468,795,2680),
Car('Summit_K4','09_Summit',2.81,1.778,2.293,-2.403,.971,1.099,.505,-2.086,1.846,.769,.006,.15,'397C80','665044','B89163',395,705,2340),
Car('Skarn_I2','10_Skarn',2.52,1.774,2.021,-2.025,.889,.87,.64,-1.855,1.87,.791,.001,.084,'A63921','75432C','AFAE9E',355,627,2125),
Car('Larch_U2','11_Larch',3.175,1.696,2.396,-2.787,.936,1.093,.839,-.638,1.914,.799,.015,.082,'D5BC8D','715647','C3C4BF',344,730,2400),
Car('Timber_C4','12_Timber',3.68,2.026,3.016,-2.729,1.17,0,0,0,3.178,1,0,0,'DDD3B5','654536','ACB1AC',548,2630,11300),
Car('Cistern_F4','13_Cistern',4.19,2.076,3.273,-2.933,1.19,0,0,0,3.062,1,0,0,'973528','5E4531','A6B5BD',655,3090,13200),
Car('Talus_D4','14_Talus',3.571,2.046,3.11,-2.694,1.21,0,0,0,3.74,1,0,0,'DFE4E1','474E51','BDC0BD',735,3410,13560)])
J=int(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1
I=[0,1,2,3,4,5,2,4,5,1,4,5,4,2][J]
car=cars[J];H=car.wb/2;F=car.front;B=car.back
ROOT=Path(__file__).resolve().parents[1]/car.folder
heavy=J>=11
tyre=.529 if heavy else .411
for path in ('Studio','Review','Game/Textures'):(ROOT/path).mkdir(parents=True,exist_ok=True)
def pick(*a):return a[I-1]

