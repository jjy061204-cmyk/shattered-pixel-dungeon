/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 흡혈 군주의 피 분신: 옥좌실 핏물 웅덩이에서 솟아나는 군주의 붉은 거울상
 *  - 군주가 혈검을 휘두르면 가까이 있는 분신도 함께 휘두름 (같은 부채꼴, 1턴 예고, 피해는 약함)
 *  - 한 대에 흩어지고, 밝은 칸에 들어서면 증발, 10턴이 지나면 웅덩이로 돌아감
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Challenges;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.VampireCastle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.VampireCastleSprites;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class BloodReflection extends Mob {

	{
		spriteClass = ReflectionSprite.class;

		HP = HT = 1;
		defenseSkill = 5;
		EXP = 0;
		maxLvl = -2;

		properties.add( Property.UNDEAD );
		properties.add( Property.BOSS_MINION );

		state = HUNTING;
	}

	private int life = 10;
	private int[] slash = null;

	@Override
	public int damageRoll() {
		return Random.NormalIntRange( 6, 10 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 20;
	}

	@Override
	protected boolean act() {
		if (VampireCastle.isLit( pos )){
			if (sprite != null) sprite.showStatus( CharSprite.WARNING, Messages.get( this, "evaporate" ) );
			dissolve();
			return true;
		}
		if (--life <= 0){
			dissolve();
			return true;
		}
		if (slash != null && paralysed <= 0){
			int[] cells = slash;
			slash = null;
			spend( attackDelay() );
			if (sprite != null && cells.length > 0) sprite.attack( cells[0] );
			for (int c : cells){
				if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( BloodParticle.BURST, 2 );
				Char ch = Actor.findChar( c );
				if (ch == null || ch == this || !ch.isAlive() || ch.alignment == alignment
						|| ch instanceof VampireLord || ch instanceof VampireShade || ch instanceof BloodReflection) continue;
				int dmg = Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) ? com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 9, 15 ) ) : com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange( 8, 13 ) );
				dmg = Math.max( 1, dmg - ch.drRoll() );
				ch.damage( dmg, this );
				if (ch == Dungeon.hero){
					Statistics.qualifiedForBossChallengeBadge = false;
					if (!ch.isAlive()){
						Dungeon.fail( this );
						GLog.n( Messages.get( this, "slash_kill" ) );
					}
				}
			}
			return true;
		}
		return super.act();
	}

	//군주가 혈검을 휘두를 때 함께 휘두름 (영웅이 가까이 있을 때만)
	public void mirrorSlash( int targetCell ){
		if (slash != null || paralysed > 0 || Dungeon.level.distance( pos, targetCell ) > 3) return;
		ArrayList<Integer> cells = VampireLord.slashCone( pos, targetCell, Dungeon.isChallenged( Challenges.STRONGER_BOSSES ) );
		if (cells.isEmpty()) return;
		slash = new int[cells.size()];
		for (int i = 0; i < slash.length; i++){
			slash[i] = cells.get( i );
			GameScene.targetedCell( slash[i], VampireLord.WARN_COLOR, 1f );
		}
		if (sprite != null) sprite.turnTo( pos, targetCell );
	}

	@Override
	public void damage( int dmg, Object src ) {
		if (dmg <= 0 || isInvulnerable( src.getClass() )){
			super.damage( dmg, src );
			return;
		}
		dissolve();
	}

	public void dissolve(){
		if (sprite != null && Dungeon.level.heroFOV[pos]){
			CellEmitter.get( pos ).burst( BloodParticle.BURST, 10 );
			Sample.INSTANCE.play( Assets.Sounds.PUFF );
		}
		destroy();
		if (sprite != null) sprite.killAndErase();
	}

	{
		immunities.add( Sleep.class );
		immunities.add( Terror.class );
		immunities.add( Charm.class );
		immunities.add( Amok.class );
	}

	private static final String LIFE = "life";
	private static final String SLASH = "slash";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( LIFE, life );
		if (slash != null) bundle.put( SLASH, slash );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		life = bundle.getInt( LIFE );
		slash = bundle.contains( SLASH ) ? bundle.getIntArray( SLASH ) : null;
	}

	//군주와 같은 모습에 붉은 빛
	public static class ReflectionSprite extends VampireCastleSprites.VampireLord {
		public ReflectionSprite(){
			super();
			tint( 0.85f, 0.05f, 0.1f, 0.55f );
		}

		@Override
		public void resetColor() {
			super.resetColor();
			tint( 0.85f, 0.05f, 0.1f, 0.55f );
		}
	}
}
