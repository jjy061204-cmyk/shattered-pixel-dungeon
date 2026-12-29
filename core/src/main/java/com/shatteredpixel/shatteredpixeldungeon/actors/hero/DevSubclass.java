/*
 * Shattered Pixel Dungeon 모드: 테스터 리모컨의 전직 변경 (12-26). 실험 모드에서만 불림
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Berserk;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChipBoon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Combo;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CommandOrders;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlyingClay;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FormQuick;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LuckyChips;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Mana;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Momentum;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.MonkEnergy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Preparation;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.SnipersMark;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.StarEther;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ThrowerBelt;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageArts;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageCast;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.ChipCase;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.KindOfWeapon;
import com.shatteredpixel.shatteredpixeldungeon.items.OilKit;
import com.shatteredpixel.shatteredpixeldungeon.items.TengusMask;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.HolyTome;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandKit;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.SpiritBow;
import com.shatteredpixel.shatteredpixeldungeon.ui.ActionIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;
import java.util.LinkedHashMap;

public class DevSubclass {

	//고를 수 있는 전직: 지금 영웅(어나더 포함)의 것 + 예전 저장의 전직이면 그것도 + 전직 없음
	public static ArrayList<HeroSubClass> choices( Hero hero ){
		ArrayList<HeroSubClass> list = new ArrayList<>();
		for (HeroSubClass s : hero.heroClass.subClasses()) list.add( s );
		if (com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.of( hero ) != null) list.add( com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Awakening.of( hero ) );
		HeroSubClass now = now( hero );
		if (now != HeroSubClass.NONE && !list.contains( now )) list.add( now );
		list.add( HeroSubClass.NONE );
		return list;
	}

	public static HeroSubClass now( Hero hero ){
		return hero.subClass == null ? HeroSubClass.NONE : hero.subClass;
	}

	public static void change( Hero hero, HeroSubClass to ){
		HeroSubClass from = now( hero );
		if (!Dungeon.experiment || to == from) return;

		leave( hero, from );
		hero.subClass = to;

		if (to == HeroSubClass.NONE){
			//3단계 특성은 전직해야 찍을 수 있으므로 모두 되돌림
			LinkedHashMap<Talent, Integer> tier = hero.talents.get( 2 );
			for (Talent t : new ArrayList<>( tier.keySet() )) tier.put( t, 0 );
		} else {
			Talent.initSubclassTalents( hero );
			TengusMask.grant( hero, to );
			//실험해 보기 쉽게 모든 부품을 담아 줌
			if (to == HeroSubClass.WANDWRIGHT && hero.belongings.getItem( WandKit.class ) != null) hero.belongings.getItem( WandKit.class ).fill();
		}

		//전직에 따라 쓸 수 없게 된 빠른 기술과 버튼
		if (AnotherMode.isMagus( hero ) && Mana.of( hero ) != null){
			Mana.of( hero ).dropOther();
			Mana.of( hero ).fill();
			com.shatteredpixel.shatteredpixeldungeon.effects.MageFX.preload( com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.School.of( hero ) );
		}
		HolyTome tome = hero.belongings.getItem( HolyTome.class );
		if (tome != null) tome.dropOther( hero );
		CrimsonGrail grail = hero.belongings.getItem( CrimsonGrail.class );
		if (grail != null && grail.quickSkill() != null && !grail.quickSkill().available( hero )) grail.setQuickSkill( grail.quickSkill() );
		if (hero.buff( LuckyChips.class ) != null) hero.buff( LuckyChips.class ).refreshButton();
		if (hero.buff( HighRollerSlots.class ) != null) hero.buff( HighRollerSlots.class ).refreshButton();
		if (hero.buff( ThrowerBelt.class ) != null) hero.buff( ThrowerBelt.class ).refreshButton();

		com.shatteredpixel.shatteredpixeldungeon.items.SkillSlot.sweep( hero );
		hero.updateHT( false );
		Item.updateQuickslot();
		BuffIndicator.refreshHero();
		ActionIndicator.refresh();
		if (hero.sprite != null){
			hero.sprite.centerEmitter().start( Speck.factory( Speck.MASK ), 0.05f, 12 );
			Sample.INSTANCE.play( Assets.Sounds.MASTERY );
		}
		if (to != HeroSubClass.NONE) SpiritBow.hint( hero );
	}

	//예전 전직이 남긴 특성·버프·아이템을 거둠
	private static void leave( Hero hero, HeroSubClass from ){
		if (from == HeroSubClass.NONE) return;

		ArrayList<LinkedHashMap<Talent, Integer>> old = new ArrayList<>();
		Talent.initSubclassTalents( from, old );
		for (Talent t : old.get( 2 ).keySet()) hero.talents.get( 2 ).remove( t );

		FlyingClay clay = hero.buff( FlyingClay.class );
		if (clay != null) clay.leave();

		Class<?>[] marks = { Berserk.class, Combo.class, Preparation.class, Momentum.class, SnipersMark.class, MonkEnergy.class,
				CommandOrders.class, FormQuick.class, StarEther.class, ChipBoon.class,
				MageArts.Aura.class, MageArts.Zone.class, MageCast.StormOrb.class, MageCast.StaticVeil.class,
				MageCast.SteelSkin.class, MageCast.BladeRing.class, MageCast.Constellation.class,
				com.shatteredpixel.shatteredpixeldungeon.actors.hero.magic.MageGrand.Orbs.class };
		for (Class<?> c : marks){
			for (Buff b : new ArrayList<>( hero.buffs() )) if (c.isInstance( b )) b.detach();
		}

		//챔피언의 두 번째 무기와 서부 쌍검술의 왼손 무기는 가방으로
		if (from == HeroSubClass.CHAMPION || from == HeroSubClass.TWIN_BLADES){
			KindOfWeapon second = hero.belongings.secondWep;
			if (second != null){
				hero.belongings.secondWep = null;
				if (!second.collect( hero.belongings.backpack )) Dungeon.level.drop( second, hero.pos ).sprite.drop();
			}
			if (from == HeroSubClass.CHAMPION) ActionIndicator.clearAction();
			else if (Swordsmanship.of( hero ) != null) Swordsmanship.of( hero ).setBeat( 0 );
		}
		if (from == HeroSubClass.CHIP_SHOOTER) take( hero, ChipCase.class );
		if (from == HeroSubClass.CUTTHROAT) take( hero, OilKit.class );
		if (from == HeroSubClass.WANDWRIGHT) take( hero, WandKit.class );
	}

	private static void take( Hero hero, Class<? extends Item> cls ){
		Item i = hero.belongings.getItem( cls );
		if (i != null) i.detachAll( hero.belongings.backpack );
	}
}
