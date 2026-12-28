/*
 * Shattered Pixel Dungeon 모드: 영웅 고유 공격 이펙트
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.CrimsonGrail;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;

//뱀파이어 갑옷 능력 2: 진조의 왕관 (성직자의 승천자의 형상처럼) — 12-21: 예전 '불멸의 피'를 합침
// 핏빛 왕관을 쓰는 순간 피가 끓어올라 최대 체력의 20%를 회복하고 해로운 효과를 씻어 냄. 15턴 동안 진조의 힘을 깨움
//  공격 피해 +25%, 준 피해의 15%만큼 회복, 받는 피해 -20%, 이동 속도 1.25배, 성배 기술 생명력 소모 절반,
//  맞힐 때마다 성배에 생명력 0.5
//  불사: 왕관을 쓴 동안 한 번, 쓰러질 피해를 받으면 왕관이 부서지며 최대 체력의 30%로 되살아나고 잠시 무적 (왕관 효과는 끝남)
//  왕관을 쓰는 동안 핏빛 성배에 '왕관 기술'이 열림: 진조의 칙령(기본) + 특성으로 권속 소환·핏빛 낙창·피의 옥좌
public class CrimsonCrown extends ArmorAbility {

	{
		baseChargeUse = 50f;
	}

	public static final float DURATION = 15f;
	public static final float HEAL = 0.2f, DAMAGE = 0.25f, LEECH = 0.15f, GUARD = 0.2f, SPEED = 1.25f, REVIVE = 0.3f;

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		float dur = DURATION;
		//다시 쓰면 지속 시간을 15턴으로 갱신 (피의 옥좌로 늘어나 더 길게 남아 있으면 그대로)
		Crown c = Buff.prolong( hero, Crown.class, dur );
		c.total = Math.max( dur, c.cooldown() );
		c.extended = false;
		//끓는 피: 곧바로 최대 체력의 20% 회복, 독·출혈·불구 같은 해로운 효과를 태워 버림
		int heal = Math.min( Math.round( hero.HT * HEAL ), hero.HT - hero.HP );
		if (heal > 0){
			hero.HP += heal;
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}
		com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing.cure( hero );
		GLog.p( Messages.get( this, "awaken" ) );

		hero.sprite.operate( hero.pos );
		//은빛 왕관이 위에서 내려와 머리에 얹히며 둘레에 은빛 별이 반짝임
		VampireFX.onBig( hero.sprite, VampireFX.B_SPARKLE, 0.45f, 1.0f ).offset( 0, -2f );
		GameScene.flash( 0x60CC1030 );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP );
		Sample.INSTANCE.play( Assets.Sounds.LEVELUP, 0.6f, 0.8f );

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		hero.spendAndNext( Actor.TICK );
	}

	public static boolean active( Char ch ){
		return ch != null && ch.buff( Crown.class ) != null;
	}

	//공격 피해 +25%, 준 피해의 15%만큼 회복
	public static int onAttack( Hero hero, Char enemy, int damage ){
		if (!active( hero ) || damage <= 0) return damage;
		damage = Math.round( damage * (1f + DAMAGE) );
		int heal = Math.min( Math.max( 1, Math.round( damage * LEECH ) ), hero.HT - hero.HP );
		if (heal > 0){
			hero.HP += heal;
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}
		//맞힐 때마다 성배에 생명력 0.5 (왕관 기술의 밑천)
		CrimsonGrail.gainLife( hero, 0.5f );
		return damage;
	}

	//받는 피해 -20%
	public static int reduceDamage( Char ch, int dmg ){
		if (!active( ch ) || dmg <= 0) return dmg;
		return Math.max( 1, Math.round( dmg * (1f - GUARD) ) );
	}

	//불사: Hero.die에서 가장 먼저 부름. 왕관을 쓴 동안 쓰러지면 왕관이 부서지며 되살아나고 true (왕관마다 한 번)
	public static boolean tryRevive( Hero hero ){
		Crown c = hero.buff( Crown.class );
		if (c == null) return false;
		c.detach();
		hero.interrupt();
		hero.HP = Math.max( 1, Math.round( hero.HT * REVIVE ) );
		com.shatteredpixel.shatteredpixeldungeon.items.potions.PotionOfHealing.cure( hero );
		Buff.prolong( hero, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invulnerability.class,
				com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invulnerability.DURATION );
		if (hero.sprite != null){
			hero.sprite.idle();
			hero.sprite.emitter().burst( com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle.BURST, 18 );
			VampireFX.onBig( hero.sprite, VampireFX.B_REVIVE, 0.5f, 0.9f );
			hero.sprite.showStatus( CharSprite.POSITIVE, Messages.get( CrimsonCrown.class, "revived_status" ) );
		}
		GameScene.flash( 0x80CC1030 );
		PixelScene.shake( 2f, 0.4f );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 0.8f );
		Sample.INSTANCE.play( Assets.Sounds.TELEPORT );
		GLog.p( Messages.get( CrimsonCrown.class, "revive" ) );
		return true;
	}

	//피의 옥좌: 왕관을 한 번 쓸 때마다 한 번만 지속 시간을 늘림
	public static boolean extend( Char ch, float turns ){
		Crown c = ch.buff( Crown.class );
		if (c == null || c.extended) return false;
		c.extended = true;
		c.total += turns;
		Buff.prolong( ch, Crown.class, c.cooldown() + turns );
		return true;
	}

	public static float speedMultiplier( Char ch ){
		return active( ch ) ? SPEED : 1f;
	}

	//성배 기술 생명력 소모 절반
	public static float costMultiplier( Char ch ){
		return active( ch ) ? 0.5f : 1f;
	}

	@Override
	public int icon() {
		return HeroIcon.CRIMSON_CROWN;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.CROWN_RETINUE, Talent.CROWN_CATACLYSM, Talent.CROWN_THRONE, Talent.HEROIC_ENERGY };
	}

	public static class Crown extends com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff {

		{
			type = buffType.POSITIVE;
		}

		public float total = DURATION;
		public boolean extended = false;

		private VampireFX.CrownImage image;

		@Override
		public int icon() {
			return BuffIndicator.UPGRADE;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 1f, 0.25f, 0.3f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (total - visualcooldown()) / total );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", Math.round( DAMAGE * 100 ), Math.round( GUARD * 100 ), Math.round( LEECH * 100 ), dispTurns() );
		}

		@Override
		public void fx( boolean on ) {
			if (on){
				ensureFx( target.sprite );
			} else if (image != null){
				image.killAndErase();
				image = null;
			}
		}

		//왕관 그림이 지금 영웅 그림을 따라다니는지 확인하고, 없으면 얹음
		// (층을 옮기거나 불러오면 영웅 그림이 새로 만들어지므로 HeroSprite.update에서도 부름)
		public boolean isImage( VampireFX.CrownImage img ){
			return image == img;
		}

		//게임 진행과 화면 그리기가 동시에 부르면 왕관이 두 개 생길 수 있어 한 번에 하나만
		public static synchronized void ensureFx( CharSprite s ){ com.watabou.noosa.LockProbe.at( "Crown.class", Crown.class );
			if (s == null || s.ch == null || s.parent == null) return;
			Crown c = s.ch.buff( Crown.class );
			if (c == null) return;
			if (c.image != null && c.image.parent != null && c.image.follows( s )) return;
			boolean first = c.image == null;
			if (c.image != null) c.image.killAndErase();
			c.image = VampireFX.CrownImage.on( s, first && c.cooldown() > c.total - 1f );
		}

		private static final String TOTAL = "total";
		private static final String EXTENDED = "extended";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( TOTAL, total );
			bundle.put( EXTENDED, extended );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			if (bundle.contains( TOTAL )) total = bundle.getFloat( TOTAL );
			extended = bundle.getBoolean( EXTENDED );
		}
	}
}
