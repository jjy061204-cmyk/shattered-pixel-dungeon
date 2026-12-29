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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.FlavourBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Talent;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.ArmorAbility;
import com.shatteredpixel.shatteredpixeldungeon.effects.BloodSwordFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.MissileWeapon;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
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

//뱀파이어 갑옷 능력 3(궁극기): 혈검 개방 (12-21, 불멸의 피 자리 — 불멸의 피는 진조의 왕관에 합침)
// 성배 기술 '피의 검'을 온전한 칼날로 구체화하는 소환 이펙트. 15턴(끝없는 밤 +3턴씩) 동안
//  근접 공격이 기사의 장검처럼 3연격으로 바뀜(HeroSprite.attack → BloodSwordFX.slash) — 1타 내려베기 → 2타 올려베기 → 3타 찌르기,
//  2턴 안에 다시 치면 다음 타로 이어지고 아니면 1타부터. 근접 피해 +30%, 입힌 피해의 20%(선혈의 칼날 +8%p씩)만큼 흡혈,
//  베기(1·2타)는 대상의 양옆(대각선이면 대상과 맞닿은 두 칸)에게, 찌르기(3타)는 피해 1.5배로 대상 너머 일직선 두 칸까지 꿰뚫어 그 피해의 50%,
//  찌르기에 맞은 적은 모두 출혈(맞은 피해의 12%, 12-21), 맞은 적은 모두 3턴 동안 핏빛 낙인으로 붉게 물듦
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
	private static void bleed( Char ch, int dmg, float frac ){
		if (frac <= 0 || ch == null || !ch.isAlive()) return;
		Buff.affect( ch, com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding.class ).set( Math.max( 1, dmg * frac ) );
	}

	//찌르기(3타)는 맞은 적 모두 기본으로 출혈 (세기 = 맞은 피해의 12%, 출혈은 모두 합쳐 그 3~4배쯤), 피의 상흔과 더해짐
	public static final float THRUST_BLEED = 0.12f;

	//맞은 적은 잠시 핏빛 낙인으로 붉게 물듦 (파멸처럼 몸 빛깔로 보여 줌, 능력치 변화 없음)
	private static void stain( Char ch ){
		if (ch == null || !ch.isAlive()) return;
		Buff.prolong( ch, Bloodstain.class, Bloodstain.DURATION );
	}

	public static class Bloodstain extends FlavourBuff {

		public static final float DURATION = 3f;

		{
			type = buffType.NEGATIVE;
			announced = false;
		}

		@Override
		public int icon() {
			return BuffIndicator.MARK;
		}

		@Override
		public void tintIcon( Image icon ) {
			icon.hardlight( 0.78f, 0.05f, 0.1f );
		}

		@Override
		public float iconFadePercent() {
			return Math.max( 0, (DURATION - visualcooldown()) / DURATION );
		}

		@Override
		public void fx( boolean on ) {
			if (target == null || target.sprite == null) return;
			if (on) target.sprite.add( CharSprite.State.BLOODSTAINED );
			else target.sprite.remove( CharSprite.State.BLOODSTAINED );
		}

		@Override
		public String desc() {
			return Messages.get( this, "desc", dispTurns() );
		}
	}

	public static float leech( Hero hero ){
		return LEECH + 0.08f * hero.pointsInTalent( Talent.FRESH_BLOOD );
	}

	public static final float THRUST = 1.5f;
	public static final int PIERCE = 2;

	//이번 공격이 몇 번째 타인지 (0 내려베기, 1 올려베기, 2 찌르기). 그림(HeroSprite.attack)과 피해(onAttack)가 같은 순간에 물어 같은 답을 받음
	public static int swingStep( Char ch ){
		Blade b = ch == null ? null : ch.buff( Blade.class );
		return b == null ? 0 : b.stepNow();
	}

	//베기가 함께 베는 칸: 대상의 양옆 (12-21 개편, 예전엔 둘레 1칸 모두).
	//  곧게(상하좌우) 벨 때는 대상의 옆 두 칸(벤 방향에 수직), 대각선으로 벨 때는 대상과 맞닿은 영웅 쪽 두 칸
	//  — 예: 왼쪽 위 대각선의 적을 베면 영웅의 위 칸과 왼쪽 칸. 지도 밖이나 줄이 넘어가는 칸은 뺌
	public static int[] slashSides( int heroPos, int enemyPos, int width, int length ){
		int hx = heroPos % width, hy = heroPos / width;
		int ex = enemyPos % width, ey = enemyPos / width;
		int dx = Integer.signum( ex - hx ), dy = Integer.signum( ey - hy );
		int[][] xy;
		if (dx != 0 && dy != 0)  xy = new int[][]{ {ex - dx, ey}, {ex, ey - dy} };
		else if (dx != 0)        xy = new int[][]{ {ex, ey - 1}, {ex, ey + 1} };
		else if (dy != 0)        xy = new int[][]{ {ex - 1, ey}, {ex + 1, ey} };
		else                     return new int[0];
		int n = 0;
		int[] out = new int[2];
		for (int[] c : xy){
			if (c[0] < 0 || c[0] >= width || c[1] < 0) continue;
			int cell = c[0] + c[1] * width;
			if (cell >= length || cell == heroPos) continue;
			out[n++] = cell;
		}
		return n == 2 ? out : java.util.Arrays.copyOf( out, n );
	}

	//이번 타에 대상 말고 함께 맞는 적: 베기는 대상의 양옆, 찌르기는 대상 너머 일직선 두 칸
	public static ArrayList<Char> struck( Char hero, Char enemy, int step ){
		ArrayList<Char> list = new ArrayList<>();
		if (hero == null || enemy == null || Dungeon.level == null) return list;
		if (step % 3 != 2){
			for (int cell : slashSides( hero.pos, enemy.pos, Dungeon.level.width(), Dungeon.level.length() )){
				Char ch = Actor.findChar( cell );
				if (ch != null && ch != enemy && ch != hero && Char.foeTarget( ch ) && !list.contains( ch )) list.add( ch );
			}
		} else {
			Ballistica line = new Ballistica( hero.pos, enemy.pos, Ballistica.WONT_STOP );
			int idx = line.path.indexOf( enemy.pos );
			if (idx < 0) return list;
			for (int i = idx + 1; i <= idx + PIERCE && i < line.path.size(); i++){
				int cell = line.path.get( i );
				if (Dungeon.level.solid[cell]) break;
				Char ch = Actor.findChar( cell );
				if (ch != null && ch != hero && ch != enemy && Char.foeTarget( ch ) && !list.contains( ch )) list.add( ch );
			}
		}
		return list;
	}

	//Hero.attackProc: 근접으로 맞힌 공격만 (던지기·원거리 제외)
	public static int onAttack( Hero hero, Char enemy, int damage ){
		Blade b = hero.buff( Blade.class );
		if (b == null || damage <= 0 || enemy == null) return damage;
		if (hero.belongings.attackingWeapon() instanceof MissileWeapon) return damage;
		if (!Dungeon.level.adjacent( hero.pos, enemy.pos ) && Dungeon.level.distance( hero.pos, enemy.pos ) > 2) return damage;

		int step = b.stepNow();
		damage = Math.round( damage * (1f + DAMAGE) );
		if (step == 2) damage = Math.round( damage * THRUST );

		int heal = Math.min( Math.max( 1, Math.round( damage * leech( hero ) ) ), hero.HT - hero.HP );
		if (heal > 0){
			hero.HP += heal;
			hero.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( heal ), FloatingText.HEALING );
		}

		//함께 맞는 적 — 그 피해의 50% (이펙트는 BloodSwordFX.slash에서 날이 지나가는 순간에 그림)
		int pts = hero.pointsInTalent( Talent.BLOOD_RETURN );
		ArrayList<Char> swept = struck( hero, enemy, step );
		float bleedFrac = 0.06f * pts + (step == 2 ? THRUST_BLEED : 0f);
		bleed( enemy, damage, bleedFrac );
		stain( enemy );
		int splash = Math.max( 1, Math.round( damage * SWEEP ) );
		for (Char ch : swept){
			ch.damage( splash, hero );
			if (ch.isAlive()){
				bleed( ch, splash, bleedFrac );
				stain( ch );
			}
		}

		if (step == 2) Sample.INSTANCE.play( Assets.Sounds.HIT_STAB, 0.9f, Random.Float( 0.75f, 0.85f ) );
		else Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 0.7f, Random.Float( 0.85f, 1.0f ) );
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

		//3연격: 마지막으로 휘두른 때와 그때의 타 (2턴 안에 다시 치면 다음 타)
		private int step = 0;
		private float lastSwing = -100;
		private float decided = -1;

		@Override
		public void fixTime( float decrement ) {
			super.fixTime( decrement );
			lastSwing -= decrement;   //저장할 때 시계가 당겨지면 함께
			decided -= decrement;
		}

		public int stepNow(){
			float now = Actor.now();
			if (decided != now){
				step = now - lastSwing <= 2.01f ? (step + 1) % 3 : 0;
				lastSwing = now;
				decided = now;
			}
			return step;
		}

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
			int next = Actor.now() - lastSwing <= 2.01f ? (step + 1) % 3 : 0;
			return Messages.get( this, "desc", Math.round( DAMAGE * 100 ), leech, (int) left, Messages.get( this, "step" + next ) );
		}

		private static final String LEFT = "left", TOTAL = "total", STEP = "step", LAST = "last_swing";

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( LEFT, left );
			bundle.put( TOTAL, total );
			bundle.put( STEP, step );
			bundle.put( LAST, lastSwing );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			left = bundle.getFloat( LEFT );
			if (bundle.contains( TOTAL )) total = bundle.getFloat( TOTAL );
			if (bundle.contains( STEP )){ step = bundle.getInt( STEP ); lastSwing = bundle.getFloat( LAST ); }
		}
	}
}
