/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 동양풍 무기의 바탕: 맞힐 때의 고유 효과(art)를 따로 두어 에테르 점토가 그 모양으로 빚어졌을 때도 같은 효과를 냄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.items.weapon.melee;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.vampire.Lifeline;
import com.shatteredpixel.shatteredpixeldungeon.effects.ArmsFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.ui.AttackIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;

import java.util.ArrayList;

public abstract class EastArm extends MeleeWeapon {

	//맞힐 때의 고유 효과. 바뀐 피해를 돌려줌
	public abstract int art( Char attacker, Char defender, int damage );

	//능력으로 때릴 때 더하는 피해
	protected abstract int boost( int lvl );

	@Override
	public int proc( Char attacker, Char defender, int damage ) {
		damage = super.proc( attacker, defender, damage );
		return defender.isAlive() ? art( attacker, defender, damage ) : damage;
	}

	@Override
	public String targetingPrompt() {
		return Messages.get( this, "prompt" );
	}

	@Override
	public String abilityInfo() {
		if (levelKnown){
			int b = boost( buffedLvl() );
			return Messages.get( this, "ability_desc", augment.damageFactor( min() + b ), augment.damageFactor( max() + b ) );
		} else {
			return Messages.get( this, "typical_ability_desc", min( 0 ) + boost( 0 ), max( 0 ) + boost( 0 ) );
		}
	}

	@Override
	public String upgradeAbilityStat( int level ){
		int b = boost( level );
		return augment.damageFactor( min( level ) + b ) + "-" + augment.damageFactor( max( level ) + b );
	}

	// ───── 함께 쓰는 것 (합성 장비도 씀) ─────

	//공격하는 이의 적: 영웅과 동료에게는 적대하는 몬스터만 (숨어 있는 흉내쟁이 등은 건드리지 않음)
	public static boolean foe( Char attacker, Char ch ){
		if (ch == null || ch == attacker || !ch.isAlive()) return false;
		if (attacker.alignment == Char.Alignment.ALLY) return ch.alignment == Char.Alignment.ENEMY && Char.foeTarget( ch );
		return ch.alignment != attacker.alignment && ch.alignment != Char.Alignment.NEUTRAL;
	}

	//벤 줄에 함께 걸리는 적: 곧게 베면 대상의 양옆 두 칸, 대각선이면 둘이 함께 맞닿은 두 칸
	public static ArrayList<Char> beside( Char attacker, Char enemy ){
		ArrayList<Char> list = new ArrayList<>();
		for (int cell : Lifeline.slashSides( attacker.pos, enemy.pos, Dungeon.level.width(), Dungeon.level.length() )){
			Char ch = Actor.findChar( cell );
			if (ch != enemy && foe( attacker, ch ) && !list.contains( ch )) list.add( ch );
		}
		return list;
	}

	//맞닿은 적 모두
	public static ArrayList<Char> around( Char attacker, int center ){
		ArrayList<Char> list = new ArrayList<>();
		for (int i : PathFinder.NEIGHBOURS8){
			int cell = center + i;
			if (cell < 0 || cell >= Dungeon.level.length()) continue;
			Char ch = Actor.findChar( cell );
			if (foe( attacker, ch ) && ch.pos != center && !list.contains( ch )) list.add( ch );
		}
		return list;
	}

	//때린 쪽으로 곧게 밀어냄
	public static void push( Char from, Char ch, int power ){
		if (!ch.isAlive() || Pushing.pushingExistsForChar( ch )) return;
		Ballistica line = new Ballistica( from.pos, ch.pos, Ballistica.STOP_TARGET );
		line = new Ballistica( line.collisionPos, line.path.get( line.path.size() - 1 ), Ballistica.PROJECTILE );
		WandOfBlastWave.throwChar( ch, line, power, true, false, from );
	}

	//닿는 적 하나를 반드시 맞히는 능력 (당파·편곤·사인검). 살아남은 적에게는 onSureHit
	protected void sureStrike( final Hero hero, Integer target ){
		if (target == null) return;
		final Char enemy = Actor.findChar( target );
		if (enemy == null || enemy == hero || hero.isCharmedBy( enemy ) || !Dungeon.level.heroFOV[target]){
			GLog.w( Messages.get( this, "ability_no_target" ) );
			return;
		}
		hero.belongings.abilityWeapon = this;
		boolean reach = hero.canAttack( enemy );
		hero.belongings.abilityWeapon = null;
		if (!reach){
			GLog.w( Messages.get( this, "ability_target_range" ) );
			return;
		}
		hero.sprite.attack( enemy.pos, new Callback() {
			@Override
			public void call() {
				beforeAbilityUsed( hero, enemy );
				AttackIndicator.target( enemy );
				if (hero.attack( enemy, 1f, augment.damageFactor( boost( buffedLvl() ) ), Char.INFINITE_ACCURACY )){
					Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
					if (enemy.isAlive()) onSureHit( hero, enemy );
					else onAbilityKill( hero, enemy );
				}
				Invisibility.dispel();
				hero.spendAndNext( hero.attackDelay() );
				afterAbilityUsed( hero );
			}
		} );
	}

	protected void onSureHit( Hero hero, Char enemy ){}

	//맞닿은 적 모두를 한 번에 때리는 능력 (철선·언월도)
	protected void sweepAround( final Hero hero, final int dmgBoost, final int push, final int fx ){
		final ArrayList<Char> targets = new ArrayList<>();
		for (Char ch : around( hero, hero.pos )){
			if (Dungeon.level.heroFOV[ch.pos] && !hero.isCharmedBy( ch )) targets.add( ch );
		}
		if (targets.isEmpty()){
			GLog.w( Messages.get( this, "ability_no_target" ) );
			return;
		}
		throwSound();
		hero.sprite.attack( targets.get( 0 ).pos, new Callback() {
			@Override
			public void call() {
				beforeAbilityUsed( hero, targets.get( 0 ) );
				ArmsFX.ring( fx, hero.sprite );
				boolean any = false;
				for (Char ch : targets){
					if (hero.attack( ch, 1f, dmgBoost, Char.INFINITE_ACCURACY )) any = true;
					if (!ch.isAlive()) onAbilityKill( hero, ch );
					else if (push > 0) push( hero, ch, push );
				}
				if (any) Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
				Invisibility.dispel();
				hero.spendAndNext( hero.attackDelay() );
				afterAbilityUsed( hero );
			}
		} );
	}
}
