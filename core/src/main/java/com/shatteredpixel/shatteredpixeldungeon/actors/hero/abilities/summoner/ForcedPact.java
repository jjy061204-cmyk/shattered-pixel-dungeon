/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환사 갑옷 능력 '강제 계약' (12-26): 지친 적을 소환진에 가둬 잠시 소환수로 부림.
 *  계약이 끝나거나 쓰러지면 시공의 결정이 되어 소환서에 스며듦
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.summoner;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.ShatteredPixelDungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.effects.VioletRingFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.TimeCrystal;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

public class ForcedPact extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final int TURNS = 15;

	//계약을 맺을 수 있는 체력 비율
	private static float threshold( Hero hero ){ return 0.5f + 0.1f * hero.pointsInTalent( Talent.HARSH_TERMS ); }

	private static int turns( Hero hero ){ return TURNS + 4 * hero.pointsInTalent( Talent.EXTENDED_TERMS ); }

	//깊이에 따른 결정의 별
	private static int stars(){ return 1 + Math.min( 2, Math.max( 0, Dungeon.scalingDepth() - 1 ) / 8 ); }

	@Override
	public String targetingPrompt(){
		return Messages.get( this, "prompt" );
	}

	@Override
	public int targetedPos( Char user, int dst ){
		return dst;
	}

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ){
		if (target == null) return;
		Char ch = Actor.findChar( target );
		if (!(ch instanceof Mob) || ch.alignment != Char.Alignment.ENEMY || !Dungeon.level.heroFOV[target]){
			GLog.w( Messages.get( this, "no_target" ) );
			return;
		}
		Mob m = (Mob) ch;
		if (m.isImmune( Pact.class ) || Char.hasProp( m, Char.Property.BOSS ) || Char.hasProp( m, Char.Property.MINIBOSS )){
			GLog.w( Messages.get( this, "immune" ) );
			return;
		}
		if (m.HP > m.HT * threshold( hero )){
			GLog.w( Messages.get( this, "too_strong", Math.round( 100 * threshold( hero ) ) ) );
			return;
		}
		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();

		//쓰러뜨린 것으로 쳐서 전리품과 경험치를 먼저 얻음
		AllyBuff.affectAndLoot( m, hero, Pact.class );
		Pact p = m.buff( Pact.class );
		if (p != null){
			p.left = p.full = turns( hero );
			p.stars = stars();
			p.count = 1 + (Random.Float() < 0.25f * hero.pointsInTalent( Talent.FINE_PRINT ) ? 1 : 0);
		}
		m.EXP = 0;
		m.HP = m.HT;
		m.clearEnemy();
		for (Mob o : Dungeon.level.mobs) if (o != m && o.isTargeting( m )) o.clearEnemy();

		VioletRingFX.circle( m.pos );
		if (m.sprite != null){
			hero.sprite.parent.add( new Chains( hero.sprite.center(), m.sprite.center(), Effects.Type.ETHEREAL_CHAIN, null ).hardlight( 0x9080FF ) );
			VioletRingFX.burst( m.sprite.center(), false );
			m.sprite.flash();
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARMS, 1f, 0.7f );
		Sample.INSTANCE.play( Assets.Sounds.CHAINS );
		GLog.p( Messages.get( this, "sealed", m.name(), turns( hero ) ) );
		hero.sprite.zap( target );
		hero.spendAndNext( Actor.TICK );
	}

	@Override
	public int icon(){ return HeroIcon.FORCED_PACT; }

	@Override
	public Talent[] talents(){
		return new Talent[]{ Talent.HARSH_TERMS, Talent.EXTENDED_TERMS, Talent.FINE_PRINT, Talent.HEROIC_ENERGY };
	}

	//계약에 묶인 적: 소환사를 따라다니며 싸움
	public static class Pact extends AllyBuff {

		{
			type = buffType.POSITIVE;
		}

		private int left = TURNS, full = TURNS, stars = 1, count = 1;
		private boolean paid = false;

		@Override
		public boolean attachTo( Char target ){
			if (super.attachTo( target )){
				if (target instanceof Mob){
					((Mob) target).tame();
				}
				return true;
			}
			return false;
		}

		@Override
		public boolean act(){
			if (--left <= 0){
				Char body = target;
				body.die( null );
				if (body.isAlive()) body.die( null );   //한 번 되살아나는 적(구울 놀)도 계약이 끝나면 완전히 쓰러짐
				if (body.isAlive()) detach();
				return true;
			}
			spend( TICK );
			return true;
		}

		//계약이 끝나면 (시간이 다 되거나 쓰러지면) 결정이 됨
		@Override
		public void detach(){
			Char body = target;
			super.detach();
			if (paid || Dungeon.hero == null || !Dungeon.hero.isAlive()) return;
			paid = true;
			TimeCrystal.give( Dungeon.hero, stars, count );
			GLog.p( Messages.get( ForcedPact.class, "crystal", body.name(), stars, count ) );
			if (ShatteredPixelDungeon.scene() instanceof GameScene && body.sprite != null && Dungeon.level.heroFOV[body.pos]){
				VioletRingFX.burst( body.sprite.center(), false );
				Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.7f, 1.4f );
			}
		}

		@Override
		public void fx( boolean on ){
			if (on) target.sprite.aura( 0x8A7CF4, 5 );
			else target.sprite.clearAura();
		}

		@Override
		public int icon(){ return BuffIndicator.CORRUPT; }

		@Override
		public void tintIcon( Image icon ){ icon.hardlight( 0.7f, 0.65f, 1.6f ); }

		@Override
		public float iconFadePercent(){ return Math.max( 0, (full - left) / (float) full ); }

		@Override
		public String iconTextDisplay(){ return Integer.toString( left ); }

		@Override
		public String desc(){ return Messages.get( this, "desc", left ); }

		private static final String LEFT = "left", FULL = "full", STARS = "stars", COUNT = "count";

		@Override
		public void storeInBundle( Bundle bundle ){
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( FULL, full );
			bundle.put( STARS, stars );
			bundle.put( COUNT, count );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ){
			super.restoreFromBundle( bundle );
			left = bundle.getInt( LEFT );
			full = Math.max( 1, bundle.getInt( FULL ) );
			stars = Math.max( 1, bundle.getInt( STARS ) );
			count = Math.max( 1, bundle.getInt( COUNT ) );
		}
	}
}
