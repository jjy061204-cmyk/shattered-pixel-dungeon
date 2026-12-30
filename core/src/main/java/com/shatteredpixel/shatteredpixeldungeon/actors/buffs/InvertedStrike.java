/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도전 '뒤집힌 던전'의 예고 공격: 바닥에 붉은 표시가 뜨고, 영웅이 한 번 움직일 틈을 준 뒤 그 칸을 침 (피할 칸을 반드시 하나 남김)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.Statistics;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Electricity;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.GooSpawn;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.GameMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.HashSet;

public class InvertedStrike extends FlavourBuff {

	public enum Kind {
		GOO,        //점액: 피해 + 산성 점액
		WAVE,       //왕관 파동
		SHURIKEN,   //수리검
		SPARK,      //DM-100 과부하
		SPAWN,      //구의 조각이 솟아남
		//갇힌 대마법사의 마법 (마법 피해): 마력·불·얼음·번개
		ARCANE, FIRE, ICE, STORM,
		CIRCLE;     //무너지는 서클의 두 번째 고리 (첫 고리와 빛깔을 다르게)

		public boolean magic(){ return this == ARCANE || this == CIRCLE || this == FIRE || this == ICE || this == STORM; }
		public int color(){ return this == FIRE ? 0xFF7A20 : this == ICE ? 0x7CD0FF : this == STORM ? 0xFFE040 : this == CIRCLE ? 0xC080FF : 0x4C90FF; }
	}

	{
		revivePersists = false;
	}

	private Kind kind = Kind.GOO;
	private int[] cells = new int[0];
	private int min, max;
	private int depth, branch;
	private Class<?> killer = null;

	//영웅이 한 번 움직일 수 있을 때까지의 시간 (느린 무기를 휘둘렀어도 피할 수 있게)
	public static float fairDelay(){
		return GameMath.gate( TICK, (int) Math.ceil( Dungeon.hero.cooldown() ), 3 * TICK );
	}

	//host: 공격의 주인 (쓰러지면 공격도 사라짐). 터지고 사라지는 몹의 공격은 영웅에게 붙임
	public static void aim( Char host, Kind kind, HashSet<Integer> cells, int min, int max, float extraDelay, Class<?> killer ){
		float delay = fairDelay() + extraDelay;
		int escape = kind != Kind.SPAWN ? leaveEscape( cells, delay ) : -1;
		if (cells.isEmpty()) return;
		InvertedStrike s = Buff.append( host, InvertedStrike.class, delay );
		s.escape = escape;
		s.kind = kind;
		s.min = min;
		s.max = max;
		s.killer = killer;
		s.depth = Dungeon.depth;
		s.branch = Dungeon.branch;
		s.cells = new int[cells.size()];
		int i = 0;
		for (int c : cells){
			s.cells[i++] = c;
			if (kind == Kind.SPAWN) GameScene.targetedCell( c, 0x30A050, delay );
			else if (kind.magic()){
				com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell tc = GameScene.targetedCell( c, kind.color(), delay );
				if (tc != null) tc.pure();
			}
			else GameScene.targetedCell( c, delay );
		}
		Dungeon.hero.interrupt();
	}

	//비워 둔 칸 (없으면 -1). 터질 때까지 다른 몹이 들어서지 않음 (ChampionStrike.keeps가 물어봄)
	private int escape = -1;
	boolean keeps( int cell ){ return escape == cell; }

	//영웅이 선 칸이 표시됐다면, 한 걸음에 닿는 칸 중 하나는 반드시 비움 (같은 때에 터지는 다른 예고까지 함께 봄). 돌려줌: 그 칸
	private static int leaveEscape( HashSet<Integer> cells, float delay ){
		int h = Dungeon.hero.pos;
		HashSet<Integer> others = new HashSet<>();
		for (Char ch : Actor.chars()) for (InvertedStrike s : ch.buffs( InvertedStrike.class )){
			if (s.kind != Kind.SPAWN && Math.abs( s.cooldown() - delay ) < 1f) for (int c : s.cells) others.add( c );
		}
		if (!cells.contains( h ) && !others.contains( h )) return -1;
		ArrayList<Integer> open = new ArrayList<>();
		int spare = -1;
		for (int n : PathFinder.NEIGHBOURS8){
			int c = h + n;
			if (!Dungeon.level.insideMap( c ) || !Dungeon.level.passable[c] || Dungeon.level.avoid[c] || Actor.findChar( c ) != null || others.contains( c )) continue;
			if (!cells.contains( c )) spare = c;
			else open.add( c );
		}
		if (spare != -1) return spare;
		//사방이 막혀 움직일 수 없으면 영웅 칸 자체를 뺌
		int c = open.isEmpty() ? h : Random.element( open );
		cells.remove( c );
		return c;
	}

	@Override
	public boolean act(){
		detach();
		if (depth != Dungeon.depth || branch != Dungeon.branch) return true;

		if (kind == Kind.SPAWN){
			for (int c : cells) GooSpawn.spawnAt( c );
			Sample.INSTANCE.play( Assets.Sounds.PUFF, 1f, 0.7f );
			return true;
		}

		boolean seen = false;
		for (int c : cells){
			if (Dungeon.level.heroFOV[c]){
				seen = true;
				switch (kind){
					case GOO:      Splash.at( c, 0x101010, 6 ); break;
					case WAVE:     Splash.at( c, 0xFFD24A, 5 ); break;
					case SHURIKEN: CellEmitter.get( c ).burst( Speck.factory( Speck.WOOL ), 1 ); break;
					case SPARK:    CellEmitter.get( c ).burst( SparkParticle.FACTORY, 5 ); break;
					case STORM:    CellEmitter.get( c ).burst( SparkParticle.FACTORY, 5 ); break;
					case FIRE:     CellEmitter.get( c ).burst( com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle.FACTORY, 5 ); break;
					case ICE:      CellEmitter.get( c ).burst( com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile.WhiteParticle.FACTORY, 5 ); break;
					case ARCANE: case CIRCLE: CellEmitter.get( c ).burst( com.shatteredpixel.shatteredpixeldungeon.effects.MageFX.Mote.RISE, 4 ); break;
					default: break;
				}
			}
			Char ch = Actor.findChar( c );
			if (ch == null || !ch.isAlive() || ch.alignment == Char.Alignment.ENEMY) continue;
			int dmg = Random.NormalIntRange( min, max ) - (kind.magic() ? 0 : ch.drRoll());
			if (dmg > 0) ch.damage( dmg, kind == Kind.FIRE ? new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage.RawFire() : kind.magic() ? new com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage.RawMagic() : kind == Kind.SPARK ? new Electricity() : this );
			if (ch.isAlive()){
				if (kind == Kind.GOO) Buff.affect( ch, Ooze.class ).set( Ooze.DURATION );
				if (kind == Kind.FIRE) Buff.affect( ch, Burning.class ).reignite( ch, 4f );
				if (kind == Kind.ICE) Buff.prolong( ch, Chill.class, 4f );
				if (kind == Kind.STORM) Buff.prolong( ch, Vulnerable.class, 4f );
			}
			if (ch == Dungeon.hero){
				Statistics.qualifiedForBossChallengeBadge = false;
				if (!ch.isAlive()){
					Dungeon.fail( killer == null ? this : killer );
					GLog.n( Messages.get( this, "ondeath" ) );
				}
			}
		}
		if (seen){
			switch (kind){
				case GOO:      Sample.INSTANCE.play( Assets.Sounds.GAS, 1f, 0.8f ); break;
				case WAVE:     Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.8f ); PixelScene.shake( 2, 0.3f ); break;
				case SHURIKEN: Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 1.2f ); break;
				case SPARK: case STORM: Sample.INSTANCE.play( Assets.Sounds.LIGHTNING ); break;
				case ARCANE: case CIRCLE: Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 0.8f ); break;
				case FIRE:     Sample.INSTANCE.play( Assets.Sounds.BURNING ); break;
				case ICE:      Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1f ); break;
				default: break;
			}
		}
		return true;
	}

	private static final String KIND = "kind", CELLS = "cells", MIN = "min", MAX = "max", DEPTH = "depth", BRANCH = "branch", KILLER = "killer";

	@Override
	public void storeInBundle( Bundle bundle ){
		super.storeInBundle( bundle );
		bundle.put( KIND, kind );
		bundle.put( CELLS, cells );
		bundle.put( "escape", escape );
		bundle.put( MIN, min );
		bundle.put( MAX, max );
		bundle.put( DEPTH, depth );
		bundle.put( BRANCH, branch );
		if (killer != null) bundle.put( KILLER, killer );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ){
		super.restoreFromBundle( bundle );
		kind = bundle.getEnum( KIND, Kind.class );
		cells = bundle.getIntArray( CELLS );
		escape = bundle.contains( "escape" ) ? bundle.getInt( "escape" ) : -1;
		min = bundle.getInt( MIN );
		max = bundle.getInt( MAX );
		depth = bundle.getInt( DEPTH );
		branch = bundle.getInt( BRANCH );
		if (bundle.contains( KILLER )) killer = bundle.getClass( KILLER );
	}
}
