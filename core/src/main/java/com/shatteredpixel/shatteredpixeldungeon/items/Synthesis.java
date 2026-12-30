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

import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ErodedScaleArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ScaleArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.AbyssRoot;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.ChargedSpellbook;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.DragonHorn;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.EarthCore;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.GolemHeart;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.LightDarkShard;
import com.shatteredpixel.shatteredpixeldungeon.items.quest.MetalShard;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.DragonBreathStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.Wand;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfAbyss;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfCorruption;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfDestruction;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfDisintegration;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfEarthCore;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfFireblast;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightAndDark;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLightning;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfLivingEarth;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfMagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfOvercharge;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfPrism;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfPrismaticLight;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfRegrowth;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfThundercloud;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfWorldTree;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AncientRuneSword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AssassinsBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.BattleAxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.CrescentBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Crossbow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.DragonSlayer;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedAssassinsBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedBattleAxe;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedCrescentBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedCrossbow;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedFlail;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedKatana;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedPyeongon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedLongsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.ErodedRunicBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Flail;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.FlickerBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.GreatDragonBlade;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Greatsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.HauntedKatana;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Katana;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Longsword;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.Pyeongon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.RunicBlade;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndBag;
import com.watabou.utils.Reflection;

import java.util.ArrayList;

public class Synthesis extends Recipe {

	public static final int ENERGY = 10, GOLD = 500;

	//{ 만들어지는 장비, 보스 소재, 바탕 장비 (, 바탕 장비 둘째) } — 소재가 같은 것끼리 모아 둘 것 (안내서가 소재마다 줄을 띄움)
	private static final Class<?>[][] TABLE = {
			{ AncientRuneSword.class, GolemHeart.class, RunicBlade.class },
			{ HauntedKatana.class, MetalShard.class, Katana.class },

			{ DragonSlayer.class, DragonHorn.class, Longsword.class },
			{ GreatDragonBlade.class, DragonHorn.class, Greatsword.class },
			{ DragonBreathStaff.class, DragonHorn.class, WandOfFireblast.class },

			//도서관장 (12-30, 사용자 요청)
			{ WandOfOvercharge.class, ChargedSpellbook.class, WandOfMagicMissile.class },
			{ WandOfThundercloud.class, ChargedSpellbook.class, WandOfLightning.class },

			{ FlickerBlade.class, LightDarkShard.class, AssassinsBlade.class },   //12-31, 사용자 요청
			{ WandOfPrism.class, LightDarkShard.class, WandOfPrismaticLight.class },
			{ WandOfDestruction.class, LightDarkShard.class, WandOfDisintegration.class },
			{ WandOfLightAndDark.class, LightDarkShard.class, WandOfPrismaticLight.class, WandOfDisintegration.class },

			{ WandOfEarthCore.class, EarthCore.class, WandOfLivingEarth.class },
			{ WandOfWorldTree.class, EarthCore.class, WandOfRegrowth.class },

			{ WandOfAbyss.class, AbyssRoot.class, WandOfCorruption.class },
			{ ErodedLongsword.class, AbyssRoot.class, Longsword.class },
			{ ErodedBattleAxe.class, AbyssRoot.class, BattleAxe.class },
			{ ErodedFlail.class, AbyssRoot.class, Flail.class },
			{ ErodedRunicBlade.class, AbyssRoot.class, RunicBlade.class },
			{ ErodedAssassinsBlade.class, AbyssRoot.class, AssassinsBlade.class },
			{ ErodedCrossbow.class, AbyssRoot.class, Crossbow.class },
			{ ErodedKatana.class, AbyssRoot.class, Katana.class },
			{ ErodedCrescentBlade.class, AbyssRoot.class, CrescentBlade.class },
			{ ErodedPyeongon.class, AbyssRoot.class, Pyeongon.class },
			{ ErodedScaleArmor.class, AbyssRoot.class, ScaleArmor.class },
	};

	//합성의 바탕이 되는 장비인지 (연금술 솥에 넣을 수 있는 장비)
	public static boolean isBase( Item item ){
		if (item == null) return false;
		for (Class<?>[] r : TABLE) for (int i = 2; i < r.length; i++) if (item.getClass() == r[i]) return true;
		return false;
	}

	//합성으로 만들어진 장비인지 (변환의 주문서로 바꿀 수 없음)
	public static boolean isMade( Item item ){
		return item != null && isMade( item.getClass() );
	}

	private static boolean isMade( Class<?> cls ){
		for (Class<?>[] r : TABLE) if (cls == r[0]) return true;
		return false;
	}

	//합성한 막대는 바탕이 된 막대로 침 (막대 종류마다 효과가 정해진 원소 폭발·삼위일체 등)
	@SuppressWarnings("unchecked")
	public static <T> Class<? extends T> rootOf( Class<? extends T> cls ){
		while (cls != null && isMade( cls )) cls = (Class<? extends T>) cls.getSuperclass();
		return cls;
	}

	private static Item find( ArrayList<Item> ingredients, Class<?> cls ){
		for (Item i : ingredients) if (i.getClass() == cls) return i;
		return null;
	}

	private static Class<?>[] row( ArrayList<Item> ingredients ){
		if (ingredients == null) return null;
		next:
		for (Class<?>[] r : TABLE){
			if (ingredients.size() != r.length - 1) continue;
			for (int i = 1; i < r.length; i++) if (find( ingredients, r[i] ) == null) continue next;
			return r;
		}
		return null;
	}

	@Override
	public boolean testIngredients( ArrayList<Item> ingredients ) {
		Class<?>[] r = row( ingredients );
		if (r == null) return false;
		for (int i = 2; i < r.length; i++){
			Item base = find( ingredients, r[i] );
			if (!base.cursedKnown || base.cursed) return false;
		}
		return true;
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
		Class<?>[] r = row( ingredients );
		for (int k = 1; k < r.length; k++){
			Item i = find( ingredients, r[k] );
			i.quantity( i.quantity() - 1 );
		}
		return result;
	}

	//강화 수치·마법 부여·증강·숙련 등은 바탕 장비의 것을 그대로 물려받음
	@Override
	public Item sampleOutput( ArrayList<Item> ingredients ) {
		if (ingredients.get( 0 ) instanceof AnyTier4) return new AnyEroded();
		Class<?>[] r = row( ingredients );
		Item base = find( ingredients, r[2] ), other = r.length > 3 ? find( ingredients, r[3] ) : null;
		Item made = (Item) Reflection.newInstance( r[0] );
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
			n.mark = w.mark;
		} else if (base instanceof Armor){
			((ErodedScaleArmor) made).inherit( (Armor) base );
		} else if (base instanceof Wand){
			Wand w = (Wand) base, v = (Wand) other, n = (Wand) made;
			//막대 둘을 합치면 더 강화된 쪽을 따르고, 다른 쪽 강화의 절반을 얹음
			if (v != null && v.trueLevel() > w.trueLevel()){
				Wand t = w; w = v; v = t;
			}
			n.level( w.trueLevel() + (v == null ? 0 : Math.max( 0, v.trueLevel() )/2) );
			n.curseInfusionBonus = w.curseInfusionBonus;
			n.resinBonus = w.resinBonus;
			n.updateLevel();
			n.curCharges = Math.min( w.curCharges + (v == null ? 0 : v.curCharges), n.maxCharges );
			n.curChargeKnown = true;
		}
		made.levelKnown = made.cursedKnown = true;
		made.cursed = false;
		return made;
	}

	//안내서에서 침식된 장비 조합들을 대신하는 '4티어 장비' 자리
	public static class AnyTier4 extends WndBag.Placeholder {

		public AnyTier4() {
			super( ItemSpriteSheet.TIER4_HOLDER );
		}

		@Override
		public String name() {
			return Messages.get( this, "name" );
		}

		@Override
		public String info() {
			return Messages.get( this, "desc" );
		}

		//합성할 수 있는 장비면 무엇이든 (솥 채우기·재료가 있는지 보기)
		@Override
		public boolean isSimilar( Item item ) {
			if (item == null || !item.cursedKnown || item.cursed) return false;
			for (Class<?>[] r : TABLE) if (isEroded( r ) && item.getClass() == r[2]) return true;
			return false;
		}
	}

	public static class AnyEroded extends WndBag.Placeholder {

		public AnyEroded() {
			super( ItemSpriteSheet.ERODED_LONGSWORD );
		}

		@Override
		public String name() {
			return Messages.get( this, "name" );
		}

		@Override
		public String info() {
			return Messages.get( this, "desc" );
		}
	}

	private static boolean isEroded( Class<?>[] r ){
		return r[1] == AbyssRoot.class && !Wand.class.isAssignableFrom( r[0] );
	}

	//연금술 안내서 '합성' 쪽에 늘어놓을 조합 (소재가 바뀌는 곳에는 null 둘 = 줄 띄움). 침식된 장비는 한 줄로 묶음
	public static ArrayList<ArrayList<Item>> examples(){
		ArrayList<ArrayList<Item>> list = new ArrayList<>();
		Class<?> last = null;
		boolean eroded = false;
		for (Class<?>[] r : TABLE){
			if (isEroded( r )){
				if (eroded) continue;
				eroded = true;
			}
			if (last != null && last != r[1]){ list.add( null ); list.add( null ); }
			last = r[1];
			ArrayList<Item> in = new ArrayList<>();
			for (int i = 2; i < r.length; i++){
				if (isEroded( r )){
					in.add( new AnyTier4() );
					continue;
				}
				Item base = (Item) Reflection.newInstance( r[i] );
				base.levelKnown = base.cursedKnown = true;
				if (base instanceof Wand) ((Wand) base).curChargeKnown = true;
				in.add( base );
			}
			in.add( (Item) Reflection.newInstance( r[1] ) );
			list.add( in );
		}
		return list;
	}
}
