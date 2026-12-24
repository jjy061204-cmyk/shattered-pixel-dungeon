/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 사슬낫 (3티어): 2칸까지 닿고 출혈을 일으킴. 결투가 능력은 사슬로 끌어당겨 베기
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.effects.Chains;
import com.shatteredpixel.shatteredpixeldungeon.effects.Effects;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.AttackIndicator;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Callback;
import com.watabou.utils.Random;

public class ChainSickle extends EastArm {

	public static final float CHANCE = 0.3f;
	public static final int PULL = 4;       //사슬이 닿는 거리

	{
		image = ItemSpriteSheet.CHAIN_SICKLE;
		hitSound = Assets.Sounds.HIT_SLASH;
		hitSoundPitch = 1.2f;

		tier = 3;
		RCH = 2;    //extra reach
	}

	@Override
	public int max( int lvl ) {
		return  5*(tier) +      //15 base, down from 20
				lvl*(tier);     //+3 per level, down from +4
	}

	@Override
	public int art( Char attacker, Char defender, int damage ) {
		if (damage > 0 && Random.Float() < CHANCE){
			Buff.affect( defender, Bleeding.class ).set( Math.max( 1f, damage * 0.5f ) );
		}
		return damage;
	}

	@Override
	protected int boost( int lvl ) {
		return 3 + lvl;
	}

	@Override
	protected void duelistAbility( final Hero hero, Integer cell ) {
		if (cell == null) return;
		final int target = cell;    //Ballistica의 칸 번호(Integer)와 값으로 견주려고 풀어 둠

		final Char enemy = Actor.findChar( target );
		if (enemy == null || enemy == hero || hero.isCharmedBy( enemy ) || !Dungeon.level.heroFOV[target]) {
			GLog.w( Messages.get( this, "ability_no_target" ) );
			return;
		}
		Ballistica line = new Ballistica( hero.pos, target, Ballistica.PROJECTILE );
		if (Dungeon.level.distance( hero.pos, target ) > PULL || line.collisionPos != target){
			GLog.w( Messages.get( this, "ability_target_range" ) );
			return;
		}

		//영웅과 가장 가까운 빈칸까지 끌어옴 (움직일 수 없는 적이나 이미 붙은 적은 그 자리에서 벰)
		int dest = -1;
		if (!Dungeon.level.adjacent( hero.pos, target ) && !Char.hasProp( enemy, Char.Property.IMMOVABLE ) && !enemy.rooted){
			for (int c : line.subPath( 1, line.dist )){
				if (c == target) break;
				if (Actor.findChar( c ) == null && !Dungeon.level.solid[c] && (Dungeon.level.passable[c] || enemy.flying)
						&& (!Char.hasProp( enemy, Char.Property.LARGE ) || Dungeon.level.openSpace[c])){
					dest = c;
					break;
				}
			}
		}

		if (dest == -1){
			hero.sprite.attack( enemy.pos, new Callback() {
				@Override
				public void call() {
					strike( hero, enemy );
				}
			} );
			return;
		}

		final int pulled = dest;
		hero.busy();
		throwSound();
		Sample.INSTANCE.play( Assets.Sounds.CHAINS );
		hero.sprite.parent.add( new Chains( hero.sprite.center(), enemy.sprite.center(), Effects.Type.CHAIN, new Callback() {
			@Override
			public void call() {
				Actor.add( new Pushing( enemy, enemy.pos, pulled, new Callback() {
					@Override
					public void call() {
						enemy.pos = pulled;
						Dungeon.level.occupyCell( enemy );
						Dungeon.observe();
						GameScene.updateFog();
						//밀기가 끝나면 곧바로 차례가 넘어가므로 여기서 바로 때리고, 베는 동작은 보여 주기만 함
						hero.sprite.attack( pulled, new Callback() {
							@Override
							public void call() {
								hero.sprite.idle();
							}
						} );
						if (enemy.isAlive()) strike( hero, enemy );
						else hero.spendAndNext( hero.attackDelay() );
					}
				} ) );
				hero.next();
			}
		} ) );
	}

	private void strike( Hero hero, Char enemy ){
		beforeAbilityUsed( hero, enemy );
		AttackIndicator.target( enemy );
		if (hero.attack( enemy, 1f, augment.damageFactor( boost( buffedLvl() ) ), Char.INFINITE_ACCURACY )){
			Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG );
			if (!enemy.isAlive()) onAbilityKill( hero, enemy );
			else Buff.affect( enemy, Bleeding.class ).set( 4 + buffedLvl() );
		}
		Invisibility.dispel();
		hero.spendAndNext( hero.attackDelay() );
		afterAbilityUsed( hero );
	}
}
