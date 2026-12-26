/*
 * Mirror Pixel Dungeon — 풍요의 뿔 '삼키는 뿔'이 내놓는 음식 (유물수집가, 12-26).
 * 삼킨 적에게 어울리는 음식을 고름. 새 몹은 성질(언데드·무생물·불·얼음…)로 저절로 갈리고, 특별한 음식을 주고 싶으면 여기에 한 줄
 */
package com.shatteredpixel.shatteredpixeldungeon.items.artifacts;

import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Bee;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DM100;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.DM200;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Elemental;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.GooSpawn;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Guard;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mimic;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Monk;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.PhantomPiranha;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Shaman;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Slime;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Succubus;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Swarm;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Thief;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.VampireBride;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.VampireShade;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Warlock;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Wraith;
import com.shatteredpixel.shatteredpixeldungeon.items.OilKit;
import com.shatteredpixel.shatteredpixeldungeon.items.food.BananaMilk;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Berry;
import com.shatteredpixel.shatteredpixeldungeon.items.food.EnergyDrink;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Bungeoppang;
import com.shatteredpixel.shatteredpixeldungeon.items.food.ChargrilledMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.ChocoCoin;
import com.shatteredpixel.shatteredpixeldungeon.items.food.CupCoffee;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Food;
import com.shatteredpixel.shatteredpixeldungeon.items.food.FortuneCookie;
import com.shatteredpixel.shatteredpixeldungeon.items.food.FrozenCarpaccio;
import com.shatteredpixel.shatteredpixeldungeon.items.food.MysteryMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.PhantomMeat;
import com.shatteredpixel.shatteredpixeldungeon.items.food.Pudding;
import com.shatteredpixel.shatteredpixeldungeon.items.food.SmallRation;
import com.shatteredpixel.shatteredpixeldungeon.items.food.StrawberryMilk;

public class HornMenu {

	public static Food dish( Mob m ){
		//몸이 없는 것
		if (m instanceof Wraith || m instanceof PhantomPiranha)                         return new PhantomMeat();
		//말랑한 것
		if (m instanceof Slime || m instanceof GooSpawn)                                return new Pudding();
		//피와 매혹
		if (m instanceof Succubus || m instanceof VampireBride || m instanceof VampireShade) return new StrawberryMilk();
		//전기로 움직이는 것
		if (m instanceof DM100 || m instanceof DM200 || m instanceof Elemental.ShockElemental) return new EnergyDrink();
		if (Char.hasProp( m, Char.Property.ICY ))                                       return new FrozenCarpaccio();
		if (Char.hasProp( m, Char.Property.FIERY ))                                     return new ChargrilledMeat();
		//앞날을 점치고 주문을 외는 것
		if (m instanceof Shaman || m instanceof Warlock || m instanceof Elemental)      return new FortuneCookie();
		//금화에 눈이 먼 것
		if (m instanceof Thief || m instanceof Mimic)                                   return new ChocoCoin();
		if (m instanceof Monk)                                                          return new CupCoffee();
		if (m instanceof Guard)                                                         return new SmallRation();
		if (Char.hasProp( m, Char.Property.DEMONIC ))                                   return new MysteryMeat();
		//뼈를 고아 낸 우유
		if (Char.hasProp( m, Char.Property.UNDEAD ))                                    return new BananaMilk();
		//돌과 흙을 틀 삼아 구움
		if (Char.hasProp( m, Char.Property.INORGANIC ))                                 return new Bungeoppang();
		if (m instanceof Swarm || m instanceof Bee)                                     return new Berry();
		if (OilKit.isBeast( m ))                                                        return new ChargrilledMeat();
		//놀처럼 도시락을 지니고 다니는 것
		return new SmallRation();
	}
}
