/*
 * Shattered Pixel Dungeon 모드: 뽑기 테마 장비가 함께 쓰는 효과 (낡은 도서관 · 외계 기술)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.gacha;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BlastParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.LibrarianRobe;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.PathFinder;

public class ThemeFx {

	public static boolean boss( Char ch ){
		return Char.hasProp( ch, Char.Property.BOSS ) || Char.hasProp( ch, Char.Property.MINIBOSS );
	}

	public static boolean foe( Char a, Char b ){
		return b != null && b != a && b.isAlive() && b.alignment != a.alignment && b.alignment != Char.Alignment.NEUTRAL;
	}

	public static void say( Char ch, int color, String text ){
		if (ch != null && ch.sprite != null && ch.sprite.visible) ch.sprite.showStatus( color, text );
	}

	//center 둘레 8칸의 적에게 피해 (except는 뺌)
	public static void splash( Char attacker, int center, int dmg, Object src, Char except ){
		if (dmg <= 0) return;
		for (int n : PathFinder.NEIGHBOURS8){
			Char ch = Actor.findChar( center + n );
			if (ch != except && foe( attacker, ch )) ch.damage( dmg, src );
		}
	}

	//center에서 radius칸 안의 적에게 피해 (except는 뺌)
	public static void blast( Char attacker, int center, int radius, int dmg, Object src, Char except ){
		if (dmg <= 0) return;
		for (Char ch : Actor.chars()){
			if (ch == except || !foe( attacker, ch )) continue;
			if (Dungeon.level.distance( center, ch.pos ) > radius) continue;
			ch.damage( dmg, src );
		}
		if (Dungeon.level.heroFOV[ center ]) CellEmitter.center( center ).burst( BlastParticle.FACTORY, 10 + 5 * radius );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 1.2f );
	}

	//target을 from 반대쪽으로 dist칸 밀침 (공격이 끝난 뒤)
	public static void knockLater( final Char target, final int from, final int dist, final Object src ){
		Actor.add( new Actor() {
			{ actPriority = VFX_PRIO; }
			@Override
			protected boolean act() {
				Actor.remove( this );
				if (target.isAlive()){
					Ballistica knock = new Ballistica( target.pos, Ballistica.beyond( from, target.pos ), Ballistica.MAGIC_BOLT );
					if (knock.dist > 0) WandOfBlastWave.throwChar( target, knock, dist, false, true, src );
				}
				return true;
			}
		} );
	}

	//target을 user 쪽으로 1칸 끌어옴 (두 칸 이상 떨어져 있을 때, 공격이 끝난 뒤)
	public static void pullLater( final Char target, final Char user, final Object src ){
		Actor.add( new Actor() {
			{ actPriority = VFX_PRIO; }
			@Override
			protected boolean act() {
				Actor.remove( this );
				if (target.isAlive() && user.isAlive() && Dungeon.level.distance( target.pos, user.pos ) >= 2){
					Ballistica pull = new Ballistica( target.pos, user.pos, Ballistica.MAGIC_BOLT );
					if (pull.dist > 1) WandOfBlastWave.throwChar( target, pull, 1, false, false, src );
				}
				return true;
			}
		} );
	}

	//공격이 끝난 뒤 target을 무작위 곳으로 날림 (보스 제외)
	public static void teleportLater( final Char target ){
		if (boss( target )) return;
		Actor.add( new Actor() {
			{ actPriority = VFX_PRIO; }
			@Override
			protected boolean act() {
				Actor.remove( this );
				if (target.isAlive()) ScrollOfTeleportation.teleportChar( target );
				return true;
			}
		} );
	}

	public static void shield( Char ch, int amt ){
		if (amt <= 0 || ch == null || !ch.isAlive()) return;
		Buff.affect( ch, Barrier.class ).incShield( amt );
		if (ch.sprite != null) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amt ), FloatingText.SHIELDING );
	}

	public static void heal( Char ch, int amt ){
		amt = Math.min( amt, ch.HT - ch.HP );
		if (amt <= 0) return;
		ch.HP += amt;
		if (ch.sprite != null) ch.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( amt ), FloatingText.HEALING );
	}

	//사서의 로브: 주문서를 읽으면 보호막 (마스터의 것은 회복) — Talent.onScrollUsed
	public static void onScrollRead( Hero hero ){
		//아카식 레코드: 책장이 가득 참
		com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.AkashicRecord.onScrollRead( hero );
		Armor a = hero.belongings.armor();
		if (!(a instanceof LibrarianRobe)) return;
		if (a.masterForged) heal( hero, Math.max( 1, Math.round( hero.HT * 0.06f ) ) );
		else shield( hero, 5 + 2 * a.buffedLvl() );
	}
}
