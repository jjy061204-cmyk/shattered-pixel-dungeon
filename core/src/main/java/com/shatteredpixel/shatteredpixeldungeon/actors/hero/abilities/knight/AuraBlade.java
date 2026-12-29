/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장 갑옷 능력 3: 오러 블레이드 (12-29, 사용자 요청 — 검술마다 다른 특수능력, 평타와 기본 이펙트 강화)
 *  열다섯 턴 동안 근접 공격에 그 피해의 25%%만큼 방어를 무시하는 오러 피해가 더해지고, 평타에 검술마다 다른 힘이 깃듦
 *   북부 꿰뚫기(뒤의 두 칸) · 남부 잔상(한 번 더) · 동방 검기(두 칸 더 멀리) · 왕실 방어막 · 서부 늘 쌍격 · 변경 충격파(둘레)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Barrier;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.sword.SwordStyle;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.SaintFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.AttackIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public class AuraBlade extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final float DURATION = 15f, BONUS = 0.25f;
	public static final float PIERCE = 0.5f, ECHO = 0.4f, WARD = 0.2f, SHOCK = 0.4f, WAKE = 0.5f, WAKE_SAME = 0.25f;
	public static final int REACH = 2, WAKE_RANGE = 4;

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		Aura a = Buff.affect( hero, Aura.class );
		a.left = DURATION;
		a.fx( true );
		Swordsmanship s = Swordsmanship.of( hero );
		if (s != null) s.setBeat( s.beat() );
		hero.sprite.operate( hero.pos );
		SwordStyleFX.kindle( hero.sprite, color( hero ) );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 1f, 1.1f );
		Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.7f, 0.7f );

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		AttackIndicator.updateState();
		hero.spendAndNext( Actor.TICK );
	}

	public static boolean active( Char ch ){ return ch != null && ch.buff( Aura.class ) != null; }

	//오러의 빛깔 (없으면 0)
	public static int color( Hero hero ){ return SwordStyle.of( hero ).color; }

	private static float bonus( Hero hero ){ return BONUS + 0.05f * hero.pointsInTalent( Talent.DENSE_AURA ); }
	private static float power( Hero hero ){ return 1f + 0.15f * hero.pointsInTalent( Talent.AURA_ESSENCE ); }

	//Swordsmanship.onStrike: 방어력까지 셈한 뒤의 피해. basic: 평타 (기술·반격이 아님), pair: 쌍격의 왼손
	public static int onStrike( final Hero hero, final Char enemy, int damage, boolean basic, boolean pair ){
		if (!active( hero ) || damage <= 0) return damage;
		final SwordStyle st = SwordStyle.of( hero );
		final int color = st.color;
		float k = bonus( hero ), more = 0.1f * hero.pointsInTalent( Talent.AURA_ESSENCE );
		if (basic && (st == SwordStyle.EAST && !Dungeon.level.adjacent( hero.pos, enemy.pos ) || st == SwordStyle.TWIN && pair)) k += more;
		int total = damage + Math.max( 1, Math.round( damage * k ) );
		if (!basic) return total;
		float pow = power( hero );
		switch (st){
			case NORTH: {
				Ballistica b = new Ballistica( hero.pos, enemy.pos, Ballistica.WONT_STOP );
				int at = b.path.indexOf( enemy.pos );
				ArrayList<Integer> run = new ArrayList<>();
				for (int i = at + 1; at >= 0 && i <= at + 2 && i < b.path.size() && !Dungeon.level.solid[b.path.get( i )]; i++) run.add( b.path.get( i ) );
				if (!run.isEmpty()) SwordStyleFX.pierce( hero, run.get( run.size() - 1 ), color );
				for (int c : run) hurt( hero, Actor.findChar( c ), enemy, total * PIERCE * pow, color );
				break;
			}
			case SOUTH: {
				final int echo = Math.max( 1, Math.round( total * ECHO * pow ) );
				//잔상이 뒤따라 한 번 더 벰
				Actor.add( new Actor() {
					{ actPriority = VFX_PRIO; }
					@Override
					protected boolean act(){
						Actor.remove( this );
						if (enemy.isAlive() && Char.foeTarget( enemy )){
							SwordStyleFX.echo( hero, enemy.sprite, color );
							enemy.damage( echo, new AuraBlade() );
						}
						return true;
					}
				} );
				break;
			}
			case ROYAL: {
				Barrier b = Buff.affect( hero, Barrier.class );
				int n = Math.min( Math.round( total * WARD * pow ), Math.round( hero.HT * 0.2f ) - b.shielding() );
				if (n > 0){
					b.incShield( n );
					hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.SHIELDING );
				}
				break;
			}
			case SAINT: {
				//빛의 검 하나가 날아올라 가까운 다른 적을 벰. 다른 적이 없으면 같은 적을 한 번 더
				Char other = null;
				for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
					if (m == enemy || !m.isAlive() || !Char.foeTarget( m ) || !Dungeon.level.heroFOV[m.pos] || Dungeon.level.distance( hero.pos, m.pos ) > WAKE_RANGE) continue;
					if (other == null || Dungeon.level.trueDistance( hero.pos, m.pos ) < Dungeon.level.trueDistance( hero.pos, other.pos )) other = m;
				}
				final Char next = other == null ? enemy : other;
				final int dmg = Math.max( 1, Math.round( total * (other == null ? WAKE_SAME : WAKE) * pow ) );
				Actor.add( new Actor() {
					{ actPriority = VFX_PRIO; }
					@Override
					protected boolean act(){
						Actor.remove( this );
						if (next.isAlive() && Char.foeTarget( next )){
							SaintFX.wake( hero, next.sprite );
							next.damage( dmg, new AuraBlade() );
						}
						return true;
					}
				} );
				break;
			}
			case HEAVY:
				SwordStyleFX.shock( enemy.sprite, color );
				for (int i : PathFinder.NEIGHBOURS8) hurt( hero, Actor.findChar( enemy.pos + i ), enemy, total * SHOCK * pow, color );
				break;
			default: break;   //동방은 닿는 거리, 서부는 늘 쌍격 (Hero.canAttack·Swordsmanship.setBeat)
		}
		return total;
	}

	private static void hurt( Hero hero, Char ch, Char but, float dmg, int color ){
		if (ch == null || ch == but || ch == hero || !Char.foeTarget( ch )) return;
		if (ch.sprite != null) SwordStyleFX.spark( ch.sprite, color );
		ch.damage( Math.max( 1, Math.round( dmg ) ), new AuraBlade() );
	}

	//동방: 검기가 두 칸 더 멀리 (Hero.canAttack)
	public static boolean reaches( Hero hero, int cell ){
		return active( hero ) && SwordStyle.of( hero ) == SwordStyle.EAST && Dungeon.level.distance( hero.pos, cell ) <= 1 + REACH
				&& hero.belongings.attackingWeapon() instanceof com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee.MeleeWeapon
				&& new Ballistica( hero.pos, cell, Ballistica.PROJECTILE ).collisionPos == cell;
	}

	//꺼지지 않는 오러: 적을 처치할 때마다 1/2/3/4턴 길어짐 (처음의 길이까지)
	public static void onKill( Hero hero ){
		Aura a = hero.buff( Aura.class );
		if (a != null) a.left = Math.min( DURATION, a.left + hero.pointsInTalent( Talent.UNDYING_AURA ) );
	}

	@Override public int icon(){ return HeroIcon.AURA_BLADE; }

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.DENSE_AURA, Talent.AURA_ESSENCE, Talent.UNDYING_AURA, Talent.HEROIC_ENERGY };
	}

	@Override
	public String desc(){
		String d = super.desc();
		Hero h = Dungeon.hero;
		if (h != null && Swordsmanship.of( h ) != null) d = Messages.get( this, "now", SwordStyle.of( h ).title(), power( h, SwordStyle.of( h ) ) ) + "\n\n" + d;
		return d;
	}

	//검술마다의 특수능력을 적은 글
	private static String power( Hero h, SwordStyle st ){
		float p = power( h );
		int n = 0;
		switch (st){
			case NORTH: n = Math.round( 100 * PIERCE * p ); break;
			case SOUTH: n = Math.round( 100 * ECHO * p ); break;
			case EAST:  n = REACH; break;
			case ROYAL: n = Math.round( 100 * WARD * p ); break;
			case HEAVY: n = Math.round( 100 * SHOCK * p ); break;
			case SAINT: return Messages.get( AuraBlade.class, "saint", WAKE_RANGE, Math.round( 100 * WAKE * p ), Math.round( 100 * WAKE_SAME * p ) );
			default: break;
		}
		return Messages.get( AuraBlade.class, st.name().toLowerCase( java.util.Locale.ENGLISH ), n );
	}

	public static class Aura extends Buff {

		{ type = buffType.POSITIVE; }

		public float left = DURATION;
		private SheetFX flare = null;

		@Override
		public boolean act() {
			fx( true );
			if (--left <= 0) detach();
			else spend( TICK );
			return true;
		}

		@Override
		public void detach() {
			super.detach();
			AttackIndicator.updateState();
		}

		//층을 옮기면 화면과 함께 사라지므로 턴마다 확인
		@Override
		public void fx( boolean on ) {
			if (on){
				if (target == null || target.sprite == null || target.sprite.parent == null || flare != null && flare.parent != null) return;
				flare = new SheetFX( FxSheet.U_FLARE ).on( target.sprite, 0, 0 ).loop();
				flare.hardlight( color( (Hero) target ) );
				flare.show();
			} else if (flare != null){
				flare.killAndErase();
				flare = null;
			}
		}

		@Override public int icon(){ return BuffIndicator.WEAPON; }
		@Override public void tintIcon( Image icon ){ icon.hardlight( target instanceof Hero ? color( (Hero) target ) : 0xFFFFFF ); }
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - left) / DURATION ); }
		@Override public String iconTextDisplay(){ return Integer.toString( (int) left ); }
		@Override public String desc(){
			Hero h = (Hero) target;
			return Messages.get( this, "desc", Math.round( 100 * bonus( h ) ), power( h, SwordStyle.of( h ) ), dispTurns( left ) );
		}

		@Override public void storeInBundle( Bundle b ){ super.storeInBundle( b ); b.put( "left", left ); }
		@Override public void restoreFromBundle( Bundle b ){ super.restoreFromBundle( b ); left = b.getFloat( "left" ); }
	}
}
