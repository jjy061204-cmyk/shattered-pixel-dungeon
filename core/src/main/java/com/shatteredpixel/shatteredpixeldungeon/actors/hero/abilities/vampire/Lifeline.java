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
import com.shatteredpixel.shatteredpixeldungeon.effects.BloodBlade;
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

//뱀파이어 갑옷 능력 3: 생명선 (12-21, 불멸의 피 자리 — 불멸의 피는 진조의 왕관에 합침)
// 자신의 피를 뽑아 피의 검을 빚어 냄. 15턴(끝없는 밤 +3턴씩) 동안
//  근접으로 맞힐 때마다 피의 검이 함께 휘둘러져: 근접 피해 +30%, 입힌 피해의 20%(선혈의 칼날 +8%p씩)만큼 흡혈
//  피의 검기(특성): 바로 옆의 다른 적 하나에게도 그 피해의 15/30/45/60%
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
		boolean fresh = b.left <= 0;
		b.left = dur;
		b.total = dur;

		hero.sprite.operate( hero.pos );
		//핏줄기가 칼날 꼴로 곧게 솟았다가 검으로 굳음
		VampireFX.on( hero.sprite, VampireFX.BLADE, 0.55f, 0.45f ).offset( hero.sprite.flipHorizontal ? -6f : 6f, -2f );
		if (fresh || b.blade == null) Blade.ensureFx( hero.sprite, true );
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

		//피의 검기: 바로 옆의 다른 적 하나
		int pts = hero.pointsInTalent( Talent.BLOOD_RETURN );
		if (pts > 0){
			ArrayList<Char> near = new ArrayList<>();
			for (int n : PathFinder.NEIGHBOURS8){
				Char ch = Actor.findChar( enemy.pos + n );
				if (ch != null && ch != hero && ch != enemy && Char.foeTarget( ch ) && Dungeon.level.adjacent( hero.pos, ch.pos )) near.add( ch );
			}
			if (!near.isEmpty()){
				Char other = Random.element( near );
				other.damage( Math.max( 1, Math.round( damage * 0.15f * pts ) ), hero );
				if (other.sprite != null){
					other.sprite.bloodBurstA( hero.sprite.center(), 3 );
					other.sprite.flash();
				}
			}
		}

		if (b.blade != null && enemy.sprite != null) b.blade.swing( enemy.sprite.center() );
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
		BloodBlade blade;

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

		@Override
		public void fx( boolean on ) {
			if (on){
				if (left > 0) ensureFx( target.sprite, false );      // 막 붙은 때(left 0)는 activate가 맺히는 연출과 함께 띄움
			} else if (blade != null){
				blade.end();
				blade = null;
			}
		}

		//검 그림이 지금 영웅 그림을 따라다니는지 확인하고, 없으면 다시 띄움 (층을 옮기면 영웅 그림이 새로 만들어짐)
		public static synchronized void ensureFx( CharSprite s, boolean form ){
			if (s == null || s.ch == null || s.parent == null) return;
			Blade b = s.ch.buff( Blade.class );
			if (b == null) return;
			if (b.blade != null && b.blade.parent != null && b.blade.follows( s )) return;
			if (b.blade != null) b.blade.killAndErase();
			b.blade = BloodBlade.on( s, form );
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
