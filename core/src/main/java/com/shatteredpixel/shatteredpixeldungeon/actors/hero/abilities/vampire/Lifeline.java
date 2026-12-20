/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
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
import com.shatteredpixel.shatteredpixeldungeon.effects.BloodSwordFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.BuffIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.HeroIcon;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

//뱀파이어 갑옷 능력 3(궁극기): 생명선 (12-21, 불멸의 피 자리 — 불멸의 피는 진조의 왕관에 합침)
// 성배 기술 '피의 검'을 온전한 칼날로 구체화하는 소환 이펙트. 15턴(끝없는 밤 +3턴씩) 동안
//  근접 공격 동작이 반투명한 붉은빛 참격으로 바뀌고(HeroSprite.attack → BloodSwordFX.slash),
//  근접으로 맞힐 때 근접 피해 +30%, 입힌 피해의 20%(선혈의 칼날 +8%p씩)만큼 흡혈,
//  참격이 둘레 1칸의 다른 적 모두와 대상 너머 한 칸까지 휩쓸어 그 피해의 50%
//  피의 상흔(특성, 예전 피의 검기 자리): 참격에 맞은 적 모두 출혈
// 다시 쓰면 지속 시간을 처음부터 다시 셈
public class Lifeline extends ArmorAbility {

	{
		baseChargeUse = 35f;
	}

	public static final float DURATION = 15f;
	public static final float DAMAGE = 0.3f;
	public static final float LEECH = 0.2f;

	@Override
	protected void activate( ClassArmor armor, Hero hero, Integer target ) {
		float dur = DURATION + 3f * hero.pointsInTalent( Talent.ENDLESS_NIGHT );
		Blade b = Buff.affect( hero, Blade.class );
		b.left = dur;
		b.total = dur;

		hero.sprite.operate( hero.pos );
		//성배 기술 '피의 검'이 온전한 칼날로 구체화됨
		BloodSwordFX.summon( hero.sprite );
		GameScene.flash( 0x30CC1030 );
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.9f, 1.2f );
		Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.8f, 0.7f );
		GLog.p( Messages.get( this, "drawn" ) );

		armor.charge -= chargeUse( hero );
		armor.updateQuickslot();
		Invisibility.dispel();
		hero.spendAndNext( Actor.TICK );
	}

	public static boolean active( Char ch ){
		return ch != null && ch.buff( Blade.class ) != null;
	}

	public static final float SWEEP = 0.5f;

	//피의 상흔(특성): 참격에 맞은 적이 피를 흘림 (출혈 수치 = 그 피해의 6%씩, 출혈은 모두 합쳐 그 3~4배쯤)
	private static void bleed( Char ch, int dmg, int pts ){
		if (pts <= 0 || ch == null || !ch.isAlive()) return;
		Buff.affect( ch, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding.class ).set( Math.max( 1, dmg * 0.06f * pts ) );
	}

	public static float leech( Hero hero ){
		return LEECH + 0.08f * hero.pointsInTalent( Talent.FRESH_BLOOD );
	}

	//Hero.attackProc: 근접으로 맞힌 공격만 (던지기·원거리 제외)
	public static int onAttack( Hero hero, Char enemy, int damage ){
		Blade b = hero.buff( Blade.class );
		if (b == null || damage <= 0 || enemy == null) return damage;
		if (hero.belongings.attackingWeapon() instanceof MissileWeapon) return damage;
		if (!Dungeon.level.adjacent( hero.pos, enemy.pos ) && Dungeon.level.distance( hero.pos, enemy.pos ) > 2) return damage;

		damage = Math.round( damage * (1f + DAMAGE) );

		int heal = Math.min( Math.max( 1, Math.round( damage * leech( hero ) ) ), hero.HT - hero.HP );
		if (heal > 0){
			hero.HP += heal;
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}

		//참격의 범위: 뱀파이어 둘레 1칸의 다른 적 모두 + 대상 너머 한 칸(참격이 꿰뚫음) — 그 피해의 50%
		int pts = hero.pointsInTalent( Talent.BLOOD_RETURN );
		int beyond = enemy.pos + (enemy.pos - hero.pos);
		ArrayList<Char> swept = new ArrayList<>();
		for (int n : PathFinder.NEIGHBOURS8){
			Char ch = Actor.findChar( hero.pos + n );
			if (ch != null && ch != enemy && Char.foeTarget( ch )) swept.add( ch );
		}
		if (Dungeon.level.adjacent( hero.pos, enemy.pos ) && beyond >= 0 && beyond < Dungeon.level.length() && !Dungeon.level.solid[beyond]){
			Char ch = Actor.findChar( beyond );
			if (ch != null && ch != enemy && Char.foeTarget( ch ) && !swept.contains( ch )) swept.add( ch );
		}
		BloodSwordFX.impact( enemy, 0.12f );
		bleed( enemy, damage, pts );
		int splash = Math.max( 1, Math.round( damage * SWEEP ) );
		for (Char ch : swept){
			ch.damage( splash, hero );
			BloodSwordFX.impact( ch, 0.2f );
			if (ch.isAlive()) bleed( ch, splash, pts );
		}
		com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene.shake( swept.isEmpty() ? 1f : 1.6f, 0.14f );

		Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.7f, Random.Float( 0.85f, 1.0f ) );
		return damage;
	}

	@Override
	public int icon() {
		return HeroIcon.LIFELINE;
	}

	@Override
	public Talent[] talents() {
		return new Talent[]{ Talent.FRESH_BLOOD, Talent.BLOOD_RETURN, Talent.ENDLESS_NIGHT, Talent.HEROIC_ENERGY };
	}

	//피의 검이 손에 있는 동안 (예전 불멸의 피 버프의 저장도 이것으로 불러옴: left·total 같은 이름)
	public static class Blade extends Buff {

		{
			type = buffType.POSITIVE;
		}

		public float left = 0;
		public float total = DURATION;

		@Override
		public boolean act() {
			left -= TICK;
			if (left <= 0){
				detach();
			} else {
				spend( TICK );
			}
			return true;
		}

		@Override
		public int icon() {
			return BuffIndicator.WEAPON;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 1f, 0.2f, 0.25f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (total - left) / total );
		}

		@Override
		public String iconTextDisplay() {
			return Integer.toString( (int) left );
		}

		@Override
		public String desc() {
			Hero h = target instanceof Hero ? (Hero) target : null;
			int leech = Math.round( 100 * (h != null ? leech( h ) : LEECH) );
			return Messages.get( this, "desc", Math.round( DAMAGE * 100 ), leech, (int) left );
		}

		private static final String LEFT = "left", TOTAL = "total";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( TOTAL, total );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			left = bundle.getFloat( LEFT );
			if (bundle.contains( TOTAL )) total = bundle.getFloat( TOTAL );
		}
	}
}
