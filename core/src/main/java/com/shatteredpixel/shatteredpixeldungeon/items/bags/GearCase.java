/*
 * Mirror Pixel Dungeon 모드: 장비 가방 (운명의 딜러·마스터 전용, 무기·갑옷만 담음)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.bags;

import com.shatteredpixel.shatteredpixeldungeon.AnotherMode;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;

//뽑기로 무기·갑옷이 쏟아지는 운명의 딜러(전직할 때)와 마스터(시작할 때)가 받는 가방.
//근접 무기·활 같은 무기와 갑옷만 담음 (투척 무기는 마법 권총집 몫)
public class GearCase extends Bag {

	{
		image = ItemSpriteSheet.GEAR_CASE;
	}

	//마스터의 것: 검은 옻칠과 금장식
	public boolean master;

	@Override
	public boolean canHold( Item item ) {
		if ((item instanceof Weapon && !(item instanceof MissileWeapon)) || item instanceof Armor){
			return super.canHold( item );
		} else {
			return false;
		}
	}

	public int capacity(){
		return 19;
	}

	//안에 든 마법사의 지팡이도 배낭에 있을 때처럼 충전됨 (이어하기 뒤에도)
	@Override
	public boolean collect( Bag container ) {
		if (!super.collect( container )) return false;
		if (owner != null){
			for (Item item : items){
				if (item instanceof MagesStaff) ((MagesStaff) item).applyWandChargeBuff( owner );
			}
		}
		return true;
	}

	@Override
	public void onDetach() {
		super.onDetach();
		for (Item item : items){
			if (item instanceof MagesStaff) ((MagesStaff) item).onDetach();
		}
	}

	@Override
	public int image() {
		return master ? ItemSpriteSheet.GEAR_CASE_M : ItemSpriteSheet.GEAR_CASE;
	}

	@Override
	public String name() {
		return master ? Messages.get( this, "master_name" ) : super.name();
	}

	@Override
	public String desc() {
		return master ? Messages.get( this, "master_desc" ) : super.desc();
	}

	@Override
	public int value() {
		return 30;
	}

	private static final String MASTER = "master";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( MASTER, master );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		master = bundle.getBoolean( MASTER );
	}

	//아직 장비 가방이 없으면 하나 줌 (전직할 때·마스터로 시작할 때·예전 저장은 뽑기 창을 열 때)
	public static void grant( Hero hero ){
		if (hero == null || hero.belongings.getItem( GearCase.class ) != null) return;
		GearCase gc = new GearCase();
		gc.master = AnotherMode.isMaster( hero );
		gc.identify();
		boolean started = Dungeon.level != null && hero.sprite != null;
		if (gc.collect( hero.belongings.backpack )){
			if (started) GLog.p( Messages.get( GearCase.class, "got", gc.name() ) );
		} else if (Dungeon.level != null){
			Dungeon.level.drop( gc, hero.pos ).sprite.drop();
		}
	}
}
