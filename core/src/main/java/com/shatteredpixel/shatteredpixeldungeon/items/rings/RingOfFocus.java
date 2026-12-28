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
package com.shatteredpixel.shatteredpixeldungeon.items.rings;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.utils.Bundle;

//모드: 몰입의 반지 (12-29, 통솔의 반지를 바꾼 것) — 같은 적을 이어서 때릴수록 피해가 커짐
public class RingOfFocus extends Ring {

	{
		icon = ItemSpriteSheet.Icons.RING_FOCUS;
		buffClass = Focus.class;
	}

	//다섯 번 쌓였을 때 단계마다 10% (격노의 반지의 공격 속도 9%와 비슷하지만, 쌓일 때까지 시간이 걸림)
	private static final double FULL = 1.1;
	public static final int STACKS = 5;
	private static final float KEEP = 6f;

	private static String full( int lvl ){
		return Messages.decimalFormat( "#.##", 100f * (Math.pow( FULL, lvl ) - 1f) );
	}

	@Override
	public String statsInfo() {
		if (isIdentified()) {
			String info = Messages.get( this, "stats", full( soloBuffedBonus() ) );
			if (isEquipped( Dungeon.hero ) && soloBuffedBonus() != combinedBuffedBonus( Dungeon.hero )) {
				info += "\n\n" + Messages.get( this, "combined_stats", full( combinedBuffedBonus( Dungeon.hero ) ) );
			}
			return info;
		} else {
			return Messages.get( this, "typical_stats", full( 1 ) );
		}
	}

	@Override
	public String upgradeStat1( int level ){
		if (cursed && cursedKnown) level = Math.min( -1, level - 3 );
		return full( level + 1 ) + "%";
	}

	@Override
	protected RingBuff buff() {
		return new Focus();
	}

	//지금까지 이어서 맞힌 횟수에 따른 피해 배율 (Char.attack)
	public static float damageMultiplier( Char attacker, Char enemy ){
		if (attacker != Dungeon.hero) return 1;
		int lvl = getBuffedBonus( attacker, Focus.class );
		Streak s = attacker.buff( Streak.class );
		if (lvl == 0 || s == null || s.foe != enemy.id()) return 1;
		return (float) Math.pow( FULL, lvl * s.count / (double) STACKS );
	}

	//공격이 적중함 (Hero.attackProc)
	public static void onHit( Hero hero, Char enemy ){
		if (getBuffedBonus( hero, Focus.class ) == 0) return;
		Streak s = hero.buff( Streak.class );
		if (s == null || s.foe != enemy.id()){
			if (s != null) s.detach();
			s = Buff.affect( hero, Streak.class );
			s.foe = enemy.id();
			s.count = 0;
		}
		s.count = Math.min( STACKS, s.count + 1 );
		Buff.prolong( hero, Streak.class, KEEP );
		BuffIndicator.refreshHero();
	}

	public class Focus extends RingBuff {
	}

	//같은 적을 이어서 때린 횟수
	public static class Streak extends FlavourBuff {

		{
			type = buffType.POSITIVE;
		}

		private int foe = 0, count = 0;

		public int count(){ return count; }

		private float bonus(){
			return (float) Math.pow( FULL, getBuffedBonus( target, Focus.class ) * count / (double) STACKS );
		}

		@Override
		public int icon() {
			return target != null && getBuffedBonus( target, Focus.class ) != 0 ? BuffIndicator.MARK : BuffIndicator.NONE;
		}

		@Override
		public void tintIcon( Image icon ) { icon.hardlight( 1f, 0.75f, 0.35f ); }

		@Override
		public float iconFadePercent() { return Math.max( 0, (KEEP - visualcooldown()) / KEEP ); }

		@Override
		public String iconTextDisplay() { return Integer.toString( count ); }

		@Override
		public String desc() {
			return Messages.get( this, "desc", count, Messages.decimalFormat( "#.##", 100f * (bonus() - 1f) ), dispTurns() );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "foe", foe );
			bundle.put( "count", count );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			foe = bundle.getInt( "foe" );
			count = bundle.getInt( "count" );
		}
	}
}
