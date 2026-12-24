/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 합성: 연금술 솥에서 보스 소재와 장비를 합쳐 새 장비를 만듦. 연금술 에너지와 금화가 함께 듦
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items;

import com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AncientRuneSword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DragonSlayer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GreatDragonBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HauntedKatana;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Katana;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Longsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RunicBlade;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class Synthesis extends Recipe {

	public static final int ENERGY = 10, GOLD = 500;

	//{ 장비, 보스 소재, 만들어지는 장비 }
	private static final Class<?>[][] TABLE = {
			{ RunicBlade.class, GolemHeart.class, AncientRuneSword.class },
			{ Katana.class, MetalShard.class, HauntedKatana.class },
			{ Longsword.class, DragonHorn.class, DragonSlayer.class },
			{ Greatsword.class, DragonHorn.class, GreatDragonBlade.class },
			{ WandOfFireblast.class, DragonHorn.class, DragonBreathStaff.class },
	};

	//합성의 바탕이 되는 장비인지 (연금술 솥에 넣을 수 있는 장비)
	public static boolean isBase( Item item ){
		if (item == null) return false;
		for (Class<?>[] r : TABLE) if (item.getClass() == r[0]) return true;
		return false;
	}

	//합성으로 만들어진 장비인지 (변환의 주문서로 바꿀 수 없음)
	public static boolean isMade( Item item ){
		if (item == null) return false;
		for (Class<?>[] r : TABLE) if (item.getClass() == r[2]) return true;
		return false;
	}

	private static Item find( ArrayList<Item> ingredients, Class<?> cls ){
		for (Item i : ingredients) if (i.getClass() == cls) return i;
		return null;
	}

	private static Class<?>[] row( ArrayList<Item> ingredients ){
		if (ingredients == null || ingredients.size() != 2) return null;
		for (Class<?>[] r : TABLE) if (find( ingredients, r[0] ) != null && find( ingredients, r[1] ) != null) return r;
		return null;
	}

	@Override
	public boolean testIngredients( ArrayList<Item> ingredients ) {
		Class<?>[] r = row( ingredients );
		if (r == null) return false;
		Item base = find( ingredients, r[0] );
		return base.cursedKnown && !base.cursed;
	}

	@Override
	public int cost( ArrayList<Item> ingredients ) {
		return ENERGY;
	}

	@Override
	public int goldCost( ArrayList<Item> ingredients ) {
		return GOLD;
	}

	@Override
	public Item brew( ArrayList<Item> ingredients ) {
		if (!testIngredients( ingredients )) return null;
		Item result = sampleOutput( ingredients );
		for (Class<?> cls : new Class<?>[]{ row( ingredients )[0], row( ingredients )[1] }){
			Item i = find( ingredients, cls );
			i.quantity( i.quantity() - 1 );
		}
		return result;
	}

	//강화 수치·마법 부여·증강·숙련 등은 바탕 장비의 것을 그대로 물려받음
	@Override
	public Item sampleOutput( ArrayList<Item> ingredients ) {
		Class<?>[] r = row( ingredients );
		Item base = find( ingredients, r[0] );
		Item made = (Item) Reflection.newInstance( r[2] );
		if (base instanceof Weapon){
			Weapon w = (Weapon) base, n = (Weapon) made;
			n.level( w.trueLevel() );
			n.enchantment = w.enchantment;
			n.enchantHardened = w.enchantHardened;
			n.curseInfusionBonus = w.curseInfusionBonus;
			n.masteryPotionBonus = w.masteryPotionBonus;
			n.augment = w.augment;
			n.ghostGift = w.ghostGift;
			n.charms.addAll( w.charms );
		} else if (base instanceof Wand){
			Wand w = (Wand) base, n = (Wand) made;
			n.level( w.trueLevel() );
			n.curseInfusionBonus = w.curseInfusionBonus;
			n.resinBonus = w.resinBonus;
			n.updateLevel();
			n.curCharges = Math.min( w.curCharges, n.maxCharges );
			n.curChargeKnown = true;
		}
		made.levelKnown = made.cursedKnown = true;
		made.cursed = false;
		return made;
	}

	//연금술 안내서 '합성' 쪽에 늘어놓을 조합
	public static ArrayList<ArrayList<Item>> examples(){
		ArrayList<ArrayList<Item>> list = new ArrayList<>();
		for (Class<?>[] r : TABLE){
			ArrayList<Item> in = new ArrayList<>();
			Item base = (Item) Reflection.newInstance( r[0] );
			base.levelKnown = base.cursedKnown = true;
			if (base instanceof Wand) ((Wand) base).curChargeKnown = true;
			in.add( base );
			in.add( (Item) Reflection.newInstance( r[1] ) );
			list.add( in );
		}
		return list;
	}
}
