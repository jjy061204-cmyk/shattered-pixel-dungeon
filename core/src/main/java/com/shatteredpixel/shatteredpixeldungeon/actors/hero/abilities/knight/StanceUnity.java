/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 기사단장 갑옷 능력 1: 공방일체 (12-29, 사용자 요청 — 지금 자세에 따라 다른 효과)
 *  열다섯 턴 동안 — 공격 자세: 근접 피해 +20%%, 맞힐 때마다 기세 1 더 / 방어 자세: 받는 피해 -25%%, 집중이 두 배로 빨리 참(펼치는 순간 바로 집중)
 *  도중에 자세를 바꾸면 효과도 그 자리에서 바뀜
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.knight;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Swordsmanship;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.SwordStyleFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;

public class StanceUnity extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final float DURATION = 15f, ATTACK = 0.2f, GUARD = 0.25f;
	private static final int FLOW_REST = 5;

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		Buff.affect( hero, Unity.class ).left = DURATION;
		Swordsmanship s = Swordsmanship.of( hero );
		if (s != null && s.guarding()) s.fillFocus();
		hero.sprite.operate( hero.pos );
		SwordStyleFX.unity( hero.sprite, s != null && s.guarding() );
		Sample.INSTANCE.play( Assets.Sounds.HIT_PARRY, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.6f, 1.2f );

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		hero.spendAndNext( Actor.TICK );
	}

	public static Unity of( Char ch ){ return ch == null ? null : ch.buff( Unity.class ); }

	//공격 자세의 피해 배율 (물 흐르듯의 다음 한 번까지)
	public static float damageMult( Hero hero, boolean guard ){
		Unity u = of( hero );
		return u == null || guard ? 1f : (1f + ATTACK) * (u.surge ? 1f + 0.15f * hero.pointsInTalent( Talent.FLOWING_STANCE ) : 1f);
	}

	public static float damageTaken( Hero hero ){ return of( hero ) == null ? 1f : 1f - GUARD; }

	//맹공세: 공격 자세에서 방어력의 10/20/30/40%를 무시
	public static float pierce( Hero hero ){
		Swordsmanship s = Swordsmanship.of( hero );
		return s == null || !s.attacking() || of( hero ) == null ? 0f : 0.1f * hero.pointsInTalent( Talent.ONSLAUGHT );
	}

	//철옹성: 방어 자세에서 튕겨 낼 때마다 최대 체력의 1/2/3/4% 회복
	public static void onParry( Hero hero ){
		//검성은 자세를 바꾸지 않으므로, 물 흐르듯은 튕겨 낼 때 (다섯 턴마다 바로 다시 준비하고 다음 공격이 강해짐)
		Unity u = of( hero );
		Swordsmanship s = Swordsmanship.of( hero );
		if (u != null && s != null && s.saint() && u.flowRest <= 0 && hero.hasTalent( Talent.FLOWING_STANCE )){
			u.flowRest = FLOW_REST;
			u.surge = true;
			s.fillFocus();
		}
		int p = of( hero ) == null ? 0 : hero.pointsInTalent( Talent.IRON_FORTRESS );
		int n = Math.min( hero.HT - hero.HP, (int) Math.ceil( hero.HT * 0.01f * p ) );
		if (n <= 0) return;
		hero.HP += n;
		if (hero.sprite != null) hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( n ), FloatingText.HEALING );
	}

	//자세를 바꿈. 물 흐르듯: 방어로 바꾸면 바로 집중, 공격으로 바꾸면 다음 공격이 강해짐 (다섯 턴마다)
	public static void onSwap( Hero hero, Swordsmanship s ){
		Unity u = of( hero );
		if (u == null) return;
		SwordStyleFX.unity( hero.sprite, s.guarding() );
		u.surge = false;
		if (u.flowRest > 0 || !hero.hasTalent( Talent.FLOWING_STANCE )) return;
		u.flowRest = FLOW_REST;
		if (s.guarding()) s.fillFocus();
		else u.surge = true;
	}

	public static void onHit( Hero hero ){
		Unity u = of( hero );
		if (u != null) u.surge = false;
	}

	@Override public int icon(){ return HeroIcon.STANCE_UNITY; }

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.ONSLAUGHT, Talent.IRON_FORTRESS, Talent.FLOWING_STANCE, Talent.HEROIC_ENERGY };
	}

	public static class Unity extends Buff {

		{ type = buffType.POSITIVE; }

		public float left = DURATION;
		private int flowRest = 0;
		private boolean surge = false;

		@Override
		public boolean act() {
			if (flowRest > 0) flowRest--;
			if (--left <= 0) detach();
			else spend( TICK );
			return true;
		}

		private boolean guard(){
			Swordsmanship s = target instanceof Hero ? Swordsmanship.of( (Hero) target ) : null;
			return s != null && s.guarding();
		}

		@Override public int icon(){ return guard() ? BuffIndicator.ARMOR : BuffIndicator.FURY; }
		@Override public void tintIcon( Image icon ){
			if (guard()) icon.hardlight( 0.6f, 0.85f, 1.3f );
			else icon.hardlight( 1.3f, 0.7f, 0.5f );
		}
		@Override public float iconFadePercent(){ return Math.max( 0, (DURATION - left) / DURATION ); }
		@Override public String iconTextDisplay(){ return Integer.toString( (int) left ); }
		@Override public String desc(){
			return Messages.get( this, guard() ? "desc_guard" : "desc_attack", guard() ? Math.round( 100 * GUARD ) : Math.round( 100 * ATTACK ) )
					+ (surge ? "\n" + Messages.get( this, "surge" ) : "") + "\n\n" + Messages.get( this, "turns", dispTurns( left ) );
		}

		@Override
		public void storeInBundle( Bundle b ){
			super.storeInBundle( b );
			b.put( "left", left ); b.put( "flow_rest", flowRest ); b.put( "surge", surge );
		}

		@Override
		public void restoreFromBundle( Bundle b ){
			super.restoreFromBundle( b );
			left = b.getFloat( "left" ); flowRest = b.getInt( "flow_rest" ); surge = b.getBoolean( "surge" );
		}
	}
}
