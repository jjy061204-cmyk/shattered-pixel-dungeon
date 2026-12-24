/*
 * Pixel Dungeon
 * Copyright (C) 2012-2015 Oleg Dolya
 *
 * Shattered Pixel Dungeon
 * Copyright (C) 2014-2026 Evan Debenham
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <http://www.gnu.org/licenses/>
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.RoseGear;
import com.shatteredpixel.shatteredpixeldungeon.items.platinum.WeaponCharm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.Weapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

//모드: 모험의 기록 — 장미의 유령 전용 4티어 무기 (유령 퀘스트에서 받은 무기가 바뀐 것)
public class AdventureRecord extends MeleeWeapon implements RoseGear {

	{
		image = ItemSpriteSheet.ADVENTURE_RECORD;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.1f;

		tier = 4;

		unique = true;
		bones = false;
		levelKnown = true;
		cursedKnown = true;
	}

	private int base = 0;

	@Override
	public void setBase( int level ) {
		base = Math.max( 0, level );
	}

	@Override
	public void followRose( int roseLevel ) {
		level( Math.max( base, Math.min( MAX_FOLLOW, roseLevel ) ) );
	}

	//산 사람의 손에는 잡히지 않음
	@Override
	public ArrayList<String> actions( Hero hero ) {
		ArrayList<String> actions = super.actions( hero );
		actions.remove( AC_EQUIP );
		return actions;
	}

	@Override
	public String defaultAction() {
		return null;
	}

	@Override
	public boolean doEquip( Hero hero ) {
		GLog.w( Messages.get( DriedRose.class, "only_ghost" ) );
		return false;
	}

	@Override
	public boolean equipSecondary( Hero hero ) {
		return doEquip( hero );
	}

	@Override
	public int STRReq( int lvl ) {
		return STR;
	}

	@Override
	public boolean isUpgradable() {
		return false;
	}

	@Override
	public boolean isIdentified() {
		return true;
	}

	@Override
	public int value() {
		return 0;
	}

	@Override
	public String info() {
		String info = desc();
		info += "\n\n" + Messages.get( this, "stats", tier, augment.damageFactor( min() ), augment.damageFactor( max() ) );
		if (augment == Augment.SPEED) info += " " + Messages.get( Weapon.class, "faster" );
		if (augment == Augment.DAMAGE) info += " " + Messages.get( Weapon.class, "stronger" );
		if (enchantment != null){
			info += "\n\n" + Messages.capitalize( Messages.get( Weapon.class, "enchanted", enchantment.name() ) );
			if (enchantHardened) info += " " + Messages.get( Weapon.class, "enchant_hardened" );
			info += " " + enchantment.desc();
		}
		String charm = WeaponCharm.info( this );
		if (!charm.isEmpty()) info += "\n\n" + charm;
		return info + "\n\n" + Messages.get( DriedRose.class, "gear_rule" );
	}

	@Override
	public String statsInfo() {
		return "";
	}

	@Override
	public String abilityInfo() {
		return "";
	}

	private static final String BASE = "base_level";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( BASE, base );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		base = bundle.getInt( BASE );
		followRose( trueLevel() );   //+10까지 오르던 판에서 저장한 것도 +7로
	}
}
