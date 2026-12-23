/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 수정 DM-300: 수정 광맥 15층 보스. 수정에 잠식되어 다시 움직이는 DM-300
 *  1단계 (100~40%): 원작 DM-300의 변형
 *  - 독가스 대신 수정 첨탑(대장장이 채굴 퀘스트)의 결정 분출: 영웅 쪽 직선 또는 영웅 둘레 마름모로,
 *    빛나는 칸으로 미리 알려 준 뒤 솟아올라 피해와 밀쳐내기. 체력이 줄수록 분출이 여러 겹으로 번짐
 *  - 낙석이 떨어진 자리 일부에 수정 덩어리가 남음 (엄폐물. 과충전한 DM이 지나가면 부서짐)
 *  - 전력 기둥 과충전은 한 번(70%), 도전 두 번(80·60%). 과충전 중에도 몇 턴마다 마름모 분출
 *  2단계 (40% 아래): 껍데기가 터지고 수정 핵이 방 한가운데 뿌리내림 (CrystalCore)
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
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CrystalVeinSprites;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.GameMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class CrystalDM300 extends DM300 {

	//예고 칸 색: 수정 DM-300 — 수정 하늘빛
	public static final int WARN_COLOR = 0x40E0FF;

	@Override
	protected int warnColor(){
		return WARN_COLOR;
	}

	{
		spriteClass = CrystalVeinSprites.DM300.class;
	}

	//과충전 중 마름모 분출 간격 (행동 횟수, 과충전 중엔 한 턴에 두 번 행동하므로 약 4턴)
	private int chargedEruptCD = 8;

	//2단계: 수정 핵이 드러났는지
	public boolean coreReleased = false;

	@Override
	public int totalPylonsToActivate() {
		return Dungeon.isChallenged(Challenges.STRONGER_BOSSES) ? 2 : 1;
	}

	@Override
	protected int chargeThreshold() {
		if (Dungeon.isChallenged(Challenges.STRONGER_BOSSES)){
			return pylonsActivated == 0 ? HT * 4 / 5 : pylonsActivated == 1 ? HT * 3 / 5 : -1;
		}
		return pylonsActivated == 0 ? HT * 7 / 10 : -1;
	}

	@Override
	protected Class<? extends FallingRockBuff> rockBuffClass() {
		return CrystalRockFall.class;
	}

	private int coreThreshold(){
		return HT * 2 / 5;
	}

	@Override
	public boolean isAlive() {
		return super.isAlive() || !coreReleased;
	}

	@Override
	public void damage( int dmg, Object src ) {
		super.damage( dmg, src );
		if (!coreReleased && !supercharged && HP <= coreThreshold()){
			HP = Math.max( 1, Math.min( HP, coreThreshold() ) );
			releaseCore();
		}
	}

	//껍데기가 터지고 수정 핵이 방 한가운데 뿌리내림
	private void releaseCore(){
		coreReleased = true;
		int w = Dungeon.level.width();
		int center = 16 + 25 * w;
		int cell = center;
		if (Actor.findChar( cell ) != null || Dungeon.level.solid[cell]){
			cell = -1;
			for (int r = 1; r <= 3 && cell == -1; r++){
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (Dungeon.level.distance( i, center ) == r && !Dungeon.level.solid[i]
							&& Dungeon.level.passable[i] && Actor.findChar( i ) == null){
						cell = i;
						break;
					}
				}
			}
			if (cell == -1) cell = pos;
		}

		if (Dungeon.level.heroFOV[pos]){
			Splash.at( pos, 0x66B3FF, 30 );
			CellEmitter.center( pos ).burst( Speck.factory( Speck.STAR ), 12 );
		}
		PixelScene.shake( 4, 1f );
		Sample.INSTANCE.play( Assets.Sounds.SHATTER );
		Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f, 0.7f );

		CrystalCore core = new CrystalCore();
		core.HT = HT;
		core.HP = HP;
		int from = pos;
		destroy();
		if (sprite != null) sprite.die();
		core.pos = cell;
		GameScene.add( core );
		Dungeon.level.occupyCell( core );
		core.release( from );
	}

	//과충전한 DM은 수정 덩어리를 들이받아 부숨
	private void smashClusters(){
		for (int n : PathFinder.NEIGHBOURS8){
			int c = pos + n;
			if (Dungeon.level.map[c] == Terrain.MINE_CRYSTAL) CrystalCore.shatterCluster( c, false );
		}
	}

	@Override
	protected boolean act() {
		if (supercharged) smashClusters();
		if (supercharged && paralysed <= 0 && Dungeon.hero.isAlive() && Dungeon.hero.invisible <= 0
				&& fieldOfView != null && fieldOfView.length == Dungeon.level.length() && fieldOfView[Dungeon.hero.pos]){
			if (--chargedEruptCD <= 0){
				chargedEruptCD = 8;
				launch(diamondWaves(Dungeon.hero.pos, 1));
			}
		}
		return super.act();
	}

	//원작의 독가스 자리에 결정 분출
	@Override
	public void ventGas( Char target ) {
		Dungeon.hero.interrupt();
		int extra = HP < HT/3 ? 2 : HP < 2*HT/3 ? 1 : 0;
		if (Random.Int(2) == 0){
			launch(lineWaves(target, extra));
		} else {
			launch(diamondWaves(target.pos, extra));
		}
	}

	private ArrayList<ArrayList<Integer>> lineWaves( Char target, int extra ){
		ArrayList<ArrayList<Integer>> waves = new ArrayList<>();
		ArrayList<Integer> cells = new ArrayList<>();
		Ballistica aim = new Ballistica(pos, target.pos, Ballistica.WONT_STOP);
		for (int i : aim.subPath(1, 8)){
			if (Dungeon.level.solid[i]) break;
			cells.add(i);
		}
		waves.add(new ArrayList<>(cells));
		for (int k = 0; k < extra; k++){
			cells.addAll(spread(cells));
			waves.add(new ArrayList<>(cells));
		}
		return waves;
	}

	private ArrayList<ArrayList<Integer>> diamondWaves( int center, int extra ){
		ArrayList<ArrayList<Integer>> waves = new ArrayList<>();
		ArrayList<Integer> cells = new ArrayList<>();
		cells.add(center);
		cells.addAll(spread(cells));
		waves.add(new ArrayList<>(cells));
		for (int k = 0; k < extra; k++){
			cells.addAll(spread(cells));
			waves.add(new ArrayList<>(cells));
		}
		return waves;
	}

	private ArrayList<Integer> spread( ArrayList<Integer> current ){
		ArrayList<Integer> out = new ArrayList<>();
		for (int i : current){
			for (int j : PathFinder.NEIGHBOURS4){
				int c = i + j;
				if (c >= 0 && c < Dungeon.level.length() && !Dungeon.level.solid[c]
						&& !out.contains(c) && !current.contains(c)){
					out.add(c);
				}
			}
		}
		return out;
	}

	private void launch( ArrayList<ArrayList<Integer>> waves ){
		if (waves.isEmpty() || waves.get(0).isEmpty()) return;
		float delay = GameMath.gate(TICK, (int)Math.ceil(Dungeon.hero.cooldown()), 3*TICK);
		for (int i : waves.get(0)){
			GameScene.targetedCell(i, WARN_COLOR, delay);
		}
		Actor.addDelayed(new Eruption(this, waves), delay);
	}

	private static final String CORE = "core_released";

	@Override
	public void storeInBundle( com.watabou.utils.Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( CORE, coreReleased );
	}

	@Override
	public void restoreFromBundle( com.watabou.utils.Bundle bundle ) {
		super.restoreFromBundle( bundle );
		coreReleased = bundle.getBoolean( CORE );
	}

	public static class CrystalSpike {}

	//낙석: 떨어진 자리 넷에 하나꼴로 수정 덩어리가 남음
	public static class CrystalRockFall extends FallingRockBuff {
		@Override
		public void affectCell( int cell ) {
			if (Random.Int( 4 ) == 0) CrystalCore.growCluster( cell );
		}
	}

	//예고한 칸에 결정이 솟아 피해를 주고 곧 부서짐 (지형은 그대로)
	public static class Eruption extends Actor {

		{ actPriority = VFX_PRIO; }

		private final CrystalDM300 boss;
		private final ArrayList<ArrayList<Integer>> waves;

		Eruption( CrystalDM300 boss, ArrayList<ArrayList<Integer>> waves ){
			this.boss = boss;
			this.waves = waves;
		}

		@Override
		protected boolean act() {
			if (waves.isEmpty() || boss == null || !boss.isAlive()){
				Actor.remove(this);
				return true;
			}
			ArrayList<Integer> cells = waves.remove(0);
			boolean stronger = Dungeon.isChallenged(Challenges.STRONGER_BOSSES);

			for (int i : cells){
				if (Dungeon.level.heroFOV[i]){
					Splash.at(i, 0x66B3FF, 5);
					CellEmitter.get(i).burst(Speck.factory(Speck.STAR), 1);
				}
			}
			for (int i : cells){
				Char ch = Actor.findChar(i);
				if (ch == null || ch instanceof DM300 || ch instanceof Pylon) continue;

				int dmg = stronger ? com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange(8, 18) ) : com.shatteredpixel.shatteredpixeldungeon.InvertedDungeon.bossDmg( Random.NormalIntRange(6, 15) );
				ch.damage(dmg, new CrystalSpike());

				//보스에게서 먼 쪽으로 밀쳐냄 (수정 첨탑처럼)
				int movePos = i;
				if (!Char.hasProp(ch, Char.Property.IMMOVABLE)){
					for (int j : PathFinder.NEIGHBOURS8){
						int c = i + j;
						if (!Dungeon.level.solid[c] && Actor.findChar(c) == null
								&& Dungeon.level.trueDistance(c, boss.pos) > Dungeon.level.trueDistance(movePos, boss.pos)){
							movePos = c;
						}
					}
				}
				if (ch.isAlive()){
					if (movePos != i){
						Actor.add(new Pushing(ch, i, movePos));
						ch.pos = movePos;
						Dungeon.level.occupyCell(ch);
					}
				} else if (ch == Dungeon.hero){
					GLog.n( Messages.capitalize(Messages.get(Char.class, "kill", boss.name())) );
					Dungeon.fail(boss);
				}
			}

			PixelScene.shake(1, 0.6f);
			Sample.INSTANCE.play(Assets.Sounds.SHATTER);

			if (!waves.isEmpty()){
				for (int i : waves.get(0)){
					GameScene.targetedCell(i, WARN_COLOR, TICK);
				}
				spend(TICK);
			} else {
				Actor.remove(this);
			}
			return true;
		}
	}
}
