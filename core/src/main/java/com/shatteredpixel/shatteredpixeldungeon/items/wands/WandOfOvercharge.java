/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 과충전의 마법 막대 (12-30, 사용자 요청): 마탄의 마법 막대 + 축전의 주문책 (items/Synthesis)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.wands;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.EastArm;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MagesStaff;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;

/*
 *  마탄이 적중할 때마다 쏜 이에게 축전이 하나씩 쌓이고(Stored), 셋이 차면 다음 한 발이 과충전탄이 됨:
 *  피해 1.5배, 둘레 여덟 칸의 적에게 그 절반, 가지고 있는 다른 마법 막대를 조금씩 충전
 */
public class WandOfOvercharge extends WandOfMagicMissile {

	public static final int FULL = 3;
	public static final float SURGE = 1.5f, SPLASH = 0.5f, REFILL = 0.5f;

	{
		image = ItemSpriteSheet.WAND_OVERCHARGE;
	}

	@Override
	public int min( int lvl ){
		return 3+lvl;
	}

	@Override
	public int max( int lvl ){
		return 10+3*lvl;
	}

	//지금 나가는 한 발이 과충전탄인지
	private boolean surging = false;

	@Override
	public int damageRoll( int lvl ){
		int dmg = super.damageRoll( lvl );
		return surging ? Math.round( dmg * SURGE ) : dmg;
	}

	@Override
	public void onZap( Ballistica bolt ){
		int cell = bolt.collisionPos;
		Char first = Actor.findChar( cell );
		Stored s = curUser.buff( Stored.class );
		surging = s != null && s.full();
		super.onZap( bolt );
		if (surging){
			s.detach();
			burst( cell );
		} else if (first != null) Buff.affect( curUser, Stored.class ).add();
		surging = false;
	}

	private void burst( int cell ){
		if (Dungeon.level.heroFOV[cell]){
			PointF p = DungeonTilemap.raisedTileCenterToWorld( cell );
			new SheetFX( FxSheet.A_WAKE ).at( p ).show();
			new SheetFX( FxSheet.A_HIT ).at( p ).show();
			Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.4f );
		}
		for (int i : PathFinder.NEIGHBOURS8){
			Char ch = Actor.findChar( cell + i );
			if (ch == null || !EastArm.foe( curUser, ch )) continue;
			wandProc( ch, chargesPerCast() );
			ch.damage( Math.round( damageRoll() * SPLASH ), this );
		}
		for (Charger c : curUser.buffs( Charger.class )) if (c.wand() != this) c.gainCharge( REFILL );
	}

	@Override
	public void onHit( MagesStaff staff, Char attacker, Char defender, int damage ){
		super.onHit( staff, attacker, defender, damage );
		Stored s = Buff.affect( attacker, Stored.class );
		if (!s.full()) s.add();
	}

	//쌓인 축전 (사라지지 않고, 과충전탄을 쏘면 모두 씀)
	public static class Stored extends Buff {

		{
			type = buffType.POSITIVE;
		}

		private int count = 0;

		public int count(){ return count; }
		public boolean full(){ return count >= FULL; }

		private void add(){
			count = Math.min( FULL, count + 1 );
			BuffIndicator.refreshHero();
		}

		@Override public int icon(){ return BuffIndicator.RECHARGING; }
		@Override public void tintIcon( Image icon ){ if (full()) icon.hardlight( 0.35f, 0.85f, 1f ); else icon.hardlight( 0.45f, 0.55f, 0.9f ); }
		@Override public String iconTextDisplay(){ return Integer.toString( count ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (FULL - count) / (float) FULL ); }
		@Override public String desc(){ return Messages.get( this, full() ? "desc_full" : "desc", count, FULL ); }

		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			b.put( "count", count );
		}

		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			count = b.getInt( "count" );
		}
	}
}
