/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 테이머 갑옷 능력 '사냥 개시' (12-26): 적 하나를 사냥감으로 정하면 동료들이 단숨에 덮치고,
 *  표시가 남은 동안 쓰러뜨린 사냥감은 그대로 캡슐에 담김
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.tamer;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Roots;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.TamerPartner;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.Armor;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public class HuntCall extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	@Override
	public String targetingPrompt(){
		return Messages.get( this, "prompt" );
	}

	@Override
	public int targetedPos( Char user, int dst ){
		return dst;
	}

	@Override
	protected void activate( ClassArmor armor, final Hero hero, Integer target ){
		if (target == null) return;
		Char ch = Actor.findChar( target );
		if (!(ch instanceof Mob) || ch.alignment != Char.Alignment.ENEMY || !Dungeon.level.heroFOV[target]){
			GLog.w( Messages.get( this, "no_target" ) );
			return;
		}
		final Mob prey = (Mob) ch;
		TamingCapsule cap = TamingCapsule.get();
		if (cap == null) return;

		//사냥감 둘레의 빈자리
		ArrayList<Integer> spots = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS8){
			int c = prey.pos + n;
			if (Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && Actor.findChar( c ) == null) spots.add( c );
		}
		ArrayList<Mob> pack = TamerPartner.activePartners();
		if (pack.isEmpty()){
			//나와 있는 동료가 없으면 캡슐에서 가장 기운찬 동료가 뛰쳐나옴
			Mob best = null;
			for (Mob m : cap.stored) if (cap.canSummon( m ) && (best == null || m.HP > best.HP)) best = m;
			if (best != null && !spots.isEmpty()){
				cap.setDown( best, spots.remove( 0 ) );
				pack.add( best );
			}
		}
		if (pack.isEmpty()){
			GLog.w( Messages.get( this, "no_partner" ) );
			return;
		}

		float cost = chargeUse( hero );
		armor.charge -= cost;
		armor.updateQuickslot();
		Invisibility.dispel();

		Prey mark = Buff.affect( prey, Prey.class, Prey.DURATION );
		mark.refund = cost * 0.15f * hero.pointsInTalent( Talent.THRILL_OF_HUNT );
		int hold = hero.pointsInTalent( Talent.SURROUND );
		if (hold > 0) Buff.prolong( prey, Roots.class, hold );

		hero.busy();
		hero.sprite.zap( prey.pos, null );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 1f, 1.3f );
		if (prey.sprite != null) prey.sprite.showStatus( CharSprite.WARNING, Messages.get( this, "marked" ) );

		final int[] waiting = { pack.size() };
		for (final Mob m : pack){
			final Callback leap = new Callback() {
				@Override
				public void call(){
					if (m.isAlive() && prey.isAlive()){
						m.attack( prey );
						if (m.sprite != null) m.sprite.idle();
					}
					if (--waiting[0] == 0) hero.spendAndNext( Actor.TICK );
				}
			};
			TamerPartner.Bond b = TamerPartner.bond( m );
			b.attackOrder( prey );
			//이미 닿는 곳에 있으면 제자리에서, 아니면 사냥감 곁으로 뛰어듦
			int spot = -1;
			if (!Dungeon.level.adjacent( m.pos, prey.pos )){
				for (int c : spots) if (spot == -1 || Dungeon.level.distance( c, m.pos ) < Dungeon.level.distance( spot, m.pos )) spot = c;
			}
			if (spot == -1){
				if (m.sprite != null && m.sprite.parent != null) m.sprite.attack( prey.pos, leap );
				else leap.call();
				continue;
			}
			spots.remove( (Integer) spot );
			final int from = m.pos, to = spot;
			m.pos = to;
			if (m.sprite == null || m.sprite.parent == null){
				leap.call();
				continue;
			}
			m.sprite.interruptMotion();
			m.sprite.jump( from, to, 10, Math.max( 0.2f, 0.06f * Dungeon.level.distance( from, to ) ), new Callback() {
				@Override
				public void call(){
					m.sprite.place( to );
					Dungeon.level.occupyCell( m );
					m.sprite.attack( prey.pos, leap );
				}
			} );
		}
	}

	@Override
	public int icon(){ return HeroIcon.HUNT_CALL; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.SURROUND, Talent.THROAT_BITE, Talent.THRILL_OF_HUNT, Talent.HEROIC_ENERGY };
	}

	// ── 다른 곳에서 부르는 갈고리

	//동료가 사냥감에게 주는 피해 배율
	public static float bonus( Char enemy ){
		return enemy != null && enemy.buff( Prey.class ) != null ? 1f + 0.1f * Dungeon.hero.pointsInTalent( Talent.THROAT_BITE ) : 1f;
	}

	//사냥감이 쓰러짐 (TamerPartner.onEnemyDeath). 캡슐에 담았으면 true
	public static boolean onPreyDown( Mob prey, Class<? extends ChampionEnemy> champ ){
		Prey p = prey.buff( Prey.class );
		TamingCapsule cap = TamingCapsule.get();
		if (p == null || cap == null) return false;
		if (!TamerPartner.tamable( prey )) return false;
		if (cap.claim( prey, champ )) return true;
		GLog.w( Messages.get( HuntCall.class, "full" ) );
		return false;
	}

	public static void refund( Mob prey ){
		Prey p = prey.buff( Prey.class );
		if (p == null || p.refund <= 0) return;
		Armor a = Dungeon.hero.belongings.armor();
		if (a instanceof ClassArmor){
			((ClassArmor) a).charge = Math.min( 100, ((ClassArmor) a).charge + p.refund );
			a.updateQuickslot();
			p.refund = 0;
		}
	}

	public static class Prey extends FlavourBuff {

		public static final float DURATION = 15f;

		{
			type = buffType.NEGATIVE;
			announced = false;
		}

		private float refund = 0;

		@Override
		public void fx( boolean on ){
			if (on) target.sprite.aura( 0xFF9040, 4 );
			else target.sprite.clearAura();
		}

		@Override
		public int icon(){ return BuffIndicator.MARK; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 1f, 0.6f, 0.25f ); }

		@Override
		public float iconFadePercent(){ return Math.max( 0, (DURATION - visualcooldown()) / DURATION ); }

		private static final String REFUND = "refund";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( REFUND, refund );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			refund = bundle.getFloat( REFUND );
		}
	}
}
