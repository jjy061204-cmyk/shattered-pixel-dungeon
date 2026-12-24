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

package com.shatteredpixel.shatteredpixeldungeon.items.armor;

import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.DriedRose;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.RoseGear;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.utils.Bundle;

import java.util.ArrayList;

//모드: 여정의 발걸음 — 장미의 유령 전용 4티어 갑옷 (유령 퀘스트에서 받은 갑옷이 바뀐 것)
public class JourneySteps extends Armor implements RoseGear {

	{
		image = ItemSpriteSheet.JOURNEY_STEPS;

		unique = true;
		bones = false;
		levelKnown = true;
		cursedKnown = true;
	}

	public JourneySteps() {
		super( 4 );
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

	//산 사람의 몸에는 걸쳐지지 않음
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
		info += "\n\n" + Messages.get( this, "stats", tier, DRMin(), DRMax() );
		if (augment == Augment.EVASION) info += " " + Messages.get( Armor.class, "evasion" );
		if (augment == Augment.DEFENSE) info += " " + Messages.get( Armor.class, "defense" );
		if (glyph != null){
			info += "\n\n" + Messages.capitalize( Messages.get( Armor.class, "inscribed", glyph.name() ) );
			if (glyphHardened) info += " " + Messages.get( Armor.class, "glyph_hardened" );
			info += " " + glyph.desc();
		}
		return info + "\n\n" + Messages.get( DriedRose.class, "gear_rule" );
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
