/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 지옥 갈림길 '거대한 도서관' 몹 (12-29, 같은 날 오후 고유 기믹으로 바꿈)
 *  서큐버스   → 잠식된 사서: 눈을 가려 소리로만 찾음. 가만히 있으면 놓치고, 던진 물건 소리에 이끌림. 주문서·마법 소리는 멀리서도 듣고 날아옴
 *  악마의 눈  → 살아 있는 마도서: 자기가 꽂혀 있던 서가 둘레에서만 맴돌며, 펼친 쪽의 마법을 예고한 뒤 씀. 닿지 않는 곳에서 맞으면 책을 덮음
 *  전갈       → 해골 필경사: 물러나지 않고 깃펜을 던짐. 받은 피해를 적어 두었다가 다음 깃펜에 실음
 *  리퍼 악마  → 책벌레: 서가로 파고들어 적 곁의 서가에서 나옴. 악마 소환진 → 좀먹은 서가: 벌레가 영웅 가까운 서가에서 나옴
 *  희귀(2.5%) → 거니는 서가: 책장인 척 숨어 있기도 하고, 앞으로 넘어지며 덮침
 *  아군이 되면(테이밍·타락 등) 서가에 얽매이지 않고 바탕 몹(서큐버스·눈·전갈·리퍼)처럼 싸움
 * 능력치는 같은 자리 원작 몹과 같게. 원시 정령 셋은 25층 도서관장이 불러냄
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.mobs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.AllyBuff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Bleeding;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Blindness;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionEnemy;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Invisibility;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Light;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Weakness;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.items.Generator;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.levels.FireBan;
import com.shatteredpixel.shatteredpixeldungeon.levels.Level;
import com.shatteredpixel.shatteredpixeldungeon.levels.Routes;
import com.shatteredpixel.shatteredpixeldungeon.levels.Terrain;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.LibrarySprites;
import com.shatteredpixel.shatteredpixeldungeon.sprites.RipperSprite;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Locale;

public class LibraryMobs {

	public static boolean active(){
		return Dungeon.branch == 0 && Dungeon.depth >= 21 && Dungeon.depth <= 25
				&& Routes.halls() == Routes.Halls.GREAT_LIBRARY;
	}

	//다음 움직임을 미리 알 수 없는 몹 (예지의 부적이 표시하지 않음)
	public interface Erratic {}

	// ───── 소리 ─────

	public static final int STEP = 7, BLOW = 10, LOUD = 16;

	//영웅이 소리를 냄. 사서는 이 소리로만 영웅을 찾음
	public static void noise( int cell, int reach ){
		if (Dungeon.level == null || Dungeon.hero == null) return;
		boolean stirred = false;
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof Librarian) stirred |= ((Librarian) m).hear( cell, reach );
		if (stirred && reach == LOUD) GLog.w( Messages.get( Librarian.class, "echo" ) );
	}

	//영웅이 숨을 죽임 (기다리기·살펴보기·떠서 움직이기)
	public static void hush(){
		if (Dungeon.level == null) return;
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof Librarian) ((Librarian) m).heard = false;
	}

	//던진 물건이 바닥에 떨어지는 소리: 그쪽으로 이끌림
	public static void clatter( int cell ){
		if (Dungeon.level == null) return;
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m instanceof Librarian) ((Librarian) m).lure( cell );
	}

	// ───── 잠식된 사서 (서큐버스 자리) ─────
	public static class Librarian extends Succubus implements Erratic {
		{
			spriteClass = LibrarySprites.Librarian.class;
			properties.remove( Property.DEMONIC );

			WANDERING = new Prowl();
		}

		boolean heard = false;      //영웅의 마지막 행동을 들었는지
		private float heardAt = 0;
		private float sureUntil = -1;   //부딪히거나 맞아서 숨을 죽여도 놓치지 않는 동안

		//저장할 때(앱을 내릴 때도) 시계가 당겨짐: 적어 둔 때도 함께 당기지 않으면 수백 턴 동안 영웅을 알고 있게 됨
		@Override
		public void fixTime( float decrement ) {
			super.fixTime( decrement );
			heardAt -= decrement;
			sureUntil -= decrement;
		}

		private boolean blind(){ return alignment == Alignment.ENEMY && buff( Amok.class ) == null; }

		boolean hear( int cell, int reach ){
			if (!blind() || !isAlive()) return false;
			if (Dungeon.level.distance( pos, cell ) > reach){
				heard = false;
				return false;
			}
			heard = true;
			heardAt = Actor.now();
			boolean calm = state != HUNTING;
			if (reach == LOUD && paralysed <= 0){
				//책장 넘기는 소리보다 큰 소리는 참지 못함: 잠에서 깨어 순간이동해 옴
				blinkCooldown = 0;
				if (state != FLEEING && calm) beckon( cell );
				return calm;
			}
			//보이지 않는 곳의 발소리는 가까울 때만 그쪽을 살피러 감
			if (state == WANDERING && Dungeon.level.distance( pos, cell ) <= 5) target = cell;
			return false;
		}

		void lure( int cell ){
			if (!blind() || state == SLEEPING || state == FLEEING || Dungeon.level.distance( pos, cell ) > BLOW) return;
			heard = false;
			target = cell;
			if (state == HUNTING) state = WANDERING;
			if (sprite != null) sprite.showInvestigate();
		}

		@Override
		protected Char chooseEnemy() {
			//듣지 못한 영웅은 눈앞에 있어도 알 수 없음 (시야는 매 턴 새로 셈하므로 이번 턴만 가려짐)
			if (heard && Actor.now() - heardAt >= 2f) heard = false;
			if (blind() && !knows() && fieldOfView != null && Dungeon.hero.pos < fieldOfView.length) fieldOfView[Dungeon.hero.pos] = false;
			return super.chooseEnemy();
		}

		//다른 곳으로 가던 길을 영웅이 막고 서 있으면, 겹쳐 서지 않고 부딪혀 알아챔
		@Override
		protected int nextStep( int target ) {
			int step = super.nextStep( target );
			if (!blind() || knows()) return step;
			if (step == Dungeon.hero.pos){
				route( null );
				touch( 4f );
				return -1;
			}
			return step;
		}

		//들은 소리의 주인은 놓치지 않음
		private class Prowl extends Mob.Wandering {
			@Override
			protected float detectionChance( Char enemy ) {
				return blind() && knows() && enemy == Dungeon.hero ? 1f : super.detectionChance( enemy );
			}
		}

		private boolean knows(){ return heard || Actor.now() < sureUntil; }

		private void touch( float turns ){
			heard = true;
			heardAt = Actor.now();
			sureUntil = heardAt + turns;
		}

		//맞으면 때린 이가 있는 곳을 앎 (화상·독 같은 것으로는 모름)
		@Override
		public void damage( int dmg, Object src ) {
			if (!(src instanceof Buff)) touch( 3f );
			super.damage( dmg, src );
		}

		@Override
		protected boolean charms() { return false; }

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			if (Random.Int( 3 ) == 0 && enemy.isAlive()){
				Buff.prolong( enemy, Blindness.class, 3f );
				Buff.prolong( enemy, Weakness.class, 6f );
				if (enemy.sprite != null && enemy.sprite.visible){
					enemy.sprite.burst( 0xFF1E2A54, 8 );
					Sample.INSTANCE.play( Assets.Sounds.WATER, 0.8f, 0.7f );
				}
			}
			return damage;
		}
	}

	// ───── 살아 있는 마도서 (악마의 눈 자리) ─────
	//펼친 쪽의 마법. 모두 바닥에 예고하고 피할 칸을 하나 남김
	public enum Page { FROST, THUNDER, CHAIN }

	public static class Grimoire extends Eye implements Erratic {

		public static final int ROAM = 3, REACH = 6;   //맴도는 거리, 마법이 닿는 거리 (모두 서가에서 잼)

		private final AiState gaze = HUNTING;   //서가에 매이지 않았을 때 (악마의 눈)
		private final AiState drift = WANDERING;

		{
			spriteClass = LibrarySprites.Grimoire.class;
			properties.remove( Property.DEMONIC );
			properties.add( Property.INORGANIC );

			HUNTING = new Guard();
			WANDERING = new Browse();
		}

		private int home = -1, shelf = -1;   //서가 앞의 칸, 꽂혀 있던 책장 (책장이 없는 곳이면 -1)
		private int page = Random.Int( Page.values().length );
		private int rest = 1;
		public volatile boolean closed = false;   //책을 덮은 모습 (그림이 봄)

		public boolean bound(){ return alignment == Alignment.ENEMY && buff( Amok.class ) == null; }
		public int home(){ return home; }
		public int shelf(){ return shelf; }
		public Page page(){ return Page.values()[page]; }

		public void settle( int cell, int shelf ){
			home = cell;
			this.shelf = shelf;
		}

		private static boolean free( int c, Char me ){
			Char ch = Actor.findChar( c );
			return Dungeon.level.passable[c] && !Dungeon.level.avoid[c] && (ch == null || ch == me) && fits( me, c );
		}

		//아직 제자리가 없으면 가장 가까운 서가를 찾음. 아무도 보지 않을 때는 그 서가에서 나온 것으로 침
		private void settle(){
			PathFinder.buildDistanceMap( pos, Dungeon.level.passable );
			int best = -1, by = -1;
			for (int c = Dungeon.level.width() + 1; c < Dungeon.level.length() - Dungeon.level.width() - 1; c++){
				if (Dungeon.level.map[c] != Terrain.BOOKSHELF) continue;
				for (int n : PathFinder.NEIGHBOURS4){
					int f = c + n;
					if (PathFinder.distance[f] == Integer.MAX_VALUE || !free( f, this ) || Dungeon.level.map[f] == Terrain.DOOR) continue;
					if (best == -1 || PathFinder.distance[f] < PathFinder.distance[best]){
						best = f;
						by = c;
					}
				}
			}
			if (best == -1){
				home = pos;
				return;
			}
			home = best;
			shelf = by;
			if (best != pos && !Dungeon.level.heroFOV[pos] && !Dungeon.level.heroFOV[best] && !rooted){
				pos = best;
				if (sprite != null) sprite.place( pos );
				Dungeon.level.occupyCell( this );
			}
		}

		private boolean near( Char ch ){ return Dungeon.level.distance( ch.pos, home ) <= REACH; }

		//책을 덮고 있는지: 닿지 않는 곳의 영웅만 남았을 때 (곁에 다른 적이 있으면 덮지 못함)
		public boolean shut(){
			if (!bound() || home == -1 || !isAlive() || state == SLEEPING || Dungeon.hero == null || near( Dungeon.hero )) return false;
			for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )) if (m.alignment == Alignment.ALLY && near( m )) return false;
			return true;
		}

		@Override
		protected boolean act() {
			if (home == -1 && bound()) settle();
			if (rest > 0) rest--;
			closed = shut();
			return super.act();
		}

		@Override
		protected boolean canAttack( Char enemy ) {
			if (!bound()) return super.canAttack( enemy );
			if (Dungeon.level.adjacent( pos, enemy.pos )) return true;
			for (ChampionEnemy c : buffs( ChampionEnemy.class )) if (c.canAttackWithExtraReach( enemy )) return true;
			return false;
		}

		@Override
		protected boolean doAttack( Char enemy ) {
			if (!bound()) return super.doAttack( enemy );
			if (sprite != null && (sprite.visible || enemy.sprite.visible)){
				sprite.attack( enemy.pos );
				return false;
			}
			attack( enemy );
			Invisibility.dispel( this );
			spend( attackDelay() );
			return true;
		}

		@Override
		public void beckon( int cell ) {
			//서가를 떠나지 않음
			if (bound() && home != -1 && Dungeon.level.distance( cell, home ) > REACH){
				if (state == SLEEPING) state = WANDERING;
				return;
			}
			super.beckon( cell );
		}

		@Override
		public void damage( int dmg, Object src ) {
			if (dmg > 0 && !(src instanceof Buff) && shut()){
				dmg = Math.max( 1, dmg / 4 );
				if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.NEUTRAL, Messages.get( this, "shut" ) );
			}
			super.damage( dmg, src );
		}

		@Override
		public String description() {
			String s = super.description();
			if (bound() && home != -1) s += "\n\n" + Messages.get( this, "page_" + page().name().toLowerCase( Locale.ENGLISH ) );
			return s;
		}

		private boolean cast( Char foe ){
			ArrayList<Integer> cells = new ArrayList<>();
			Level l = Dungeon.level;
			ChampionStrike s;
			switch (page()){
				case FROST: default:
					for (int n : PathFinder.NEIGHBOURS9) if (!l.solid[foe.pos + n]) cells.add( foe.pos + n );
					s = ChampionStrike.aim( this, ChampionStrike.Style.ICE, cells, 20, 32, 0 );
					break;
				case THUNDER: {
					Ballistica b = new Ballistica( pos, foe.pos, Ballistica.STOP_SOLID );
					cells.addAll( b.subPath( 1, Math.min( 8, b.dist ) ) );
					if (!cells.contains( foe.pos )) return false;
					s = ChampionStrike.aim( this, ChampionStrike.Style.STORM, cells, 24, 36, 0 );
					break;
				}
				case CHAIN:
					cells.add( foe.pos );
					for (int n : PathFinder.NEIGHBOURS4) for (int i = 1, c = foe.pos + n; i <= 2 && l.insideMap( c ) && !l.solid[c]; i++, c += n) cells.add( c );
					s = ChampionStrike.aim( this, ChampionStrike.Style.VINE, cells, 14, 22, 0 );
					break;
			}
			page = (page + 1) % Page.values().length;
			rest = Random.IntRange( 3, 4 );
			if (sprite != null){
				((LibrarySprites.Grimoire) sprite).turnPage( foe.pos );
				if (sprite.visible) sprite.emitter().burst( LibrarySprites.Page.BURST, 5 );
			}
			return true;
		}

		//서가 둘레에서 상대와 두세 칸 거리를 두고 떠다님
		private boolean hover( Char foe ){
			int best = -1;
			float score = 0;
			for (int n : PathFinder.NEIGHBOURS8){
				int c = pos + n;
				if (!Dungeon.level.insideMap( c ) || !cellIsPathable( c ) || Dungeon.level.distance( c, home ) > ROAM || ChampionStrike.keeps( this, c )) continue;
				float v = Random.Float() - Math.abs( Dungeon.level.distance( c, foe.pos ) - 3 );
				if (best == -1 || v > score){
					best = c;
					score = v;
				}
			}
			if (best == -1 || rooted) return false;
			int old = pos;
			move( best );
			spend( 1 / speed() );
			moveSprite( old, pos );
			return true;
		}

		//서가로 돌아감. 이미 돌아와 있으면 닳은 책장을 고침
		private boolean retreat(){
			target = home;
			int old = pos;
			if (pos != home && getCloser( home )){
				spend( 1 / speed() );
				return moveSprite( old, pos );
			}
			if (HP < HT) HP = Math.min( HT, HP + 3 );
			spend( TICK );
			return true;
		}

		private class Guard extends Mob.Hunting {
			@Override
			public boolean act( boolean enemyInFOV, boolean justAlerted ) {
				if (!bound() || home == -1) return gaze.act( enemyInFOV, justAlerted );
				enemySeen = enemyInFOV;
				if (ChampionStrike.pending( Grimoire.this )){
					spend( TICK );
					return true;
				}
				if (handleRecentAttackers()) return act( true, justAlerted );
				if (enemy == null || !enemyInFOV || !near( enemy ) || isCharmedBy( enemy )){
					//닿지 않으면 쫓지 않고 서가로 돌아감
					recentlyAttackedBy.clear();
					state = WANDERING;
					if (sprite != null) sprite.showLost();
					return retreat();
				}
				//떠밀려 났으면 먼저 서가 곁으로
				if (Dungeon.level.distance( pos, home ) > ROAM) return retreat();
				target = enemy.pos;
				if (rest <= 0 && cast( enemy )){
					if (sprite != null) sprite.turnTo( pos, enemy.pos );
					spend( ChampionStrike.delay( Grimoire.this ) );
					return true;
				}
				if (canAttack( enemy ) && (rest % 2 == 1 || Dungeon.level.distance( pos, home ) >= ROAM)) return doAttack( enemy );
				if (hover( enemy )) return true;
				if (canAttack( enemy )) return doAttack( enemy );
				spend( TICK );
				return true;
			}
		}

		private class Browse extends Mob.Wandering {
			@Override
			public boolean act( boolean enemyInFOV, boolean justAlerted ) {
				if (!bound() || home == -1) return drift.act( enemyInFOV, justAlerted );
				return super.act( enemyInFOV && near( enemy ), justAlerted );
			}

			@Override
			protected int randomDestination() {
				if (!bound() || home == -1) return super.randomDestination();
				ArrayList<Integer> around = new ArrayList<>();
				PathFinder.buildDistanceMap( home, Dungeon.level.passable, ROAM );
				for (int c = 0; c < PathFinder.distance.length; c++) if (PathFinder.distance[c] != Integer.MAX_VALUE && !Dungeon.level.avoid[c]) around.add( c );
				return around.isEmpty() ? home : Random.element( around );
			}

			@Override
			protected boolean continueWandering() {
				if (bound() && home != -1 && (target == -1 || Dungeon.level.distance( target, home ) > ROAM)) target = home;
				if (Dungeon.level.distance( pos, home ) > ROAM || HP < HT && shut()){
					enemySeen = false;
					return retreat();
				}
				return super.continueWandering();
			}
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "home", home );
			bundle.put( "shelf", shelf );
			bundle.put( "page", page );
			bundle.put( "rest", rest );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			home = bundle.contains( "home" ) ? bundle.getInt( "home" ) : -1;
			shelf = bundle.contains( "shelf" ) ? bundle.getInt( "shelf" ) : -1;
			page = Math.abs( bundle.getInt( "page" ) ) % Page.values().length;
			rest = bundle.getInt( "rest" );
		}
	}

	// ───── 해골 필경사 (전갈 자리) ─────
	public static class Scribe extends Scorpio {
		{
			spriteClass = LibrarySprites.Scribe.class;
			properties.remove( Property.DEMONIC );
			properties.add( Property.UNDEAD );
		}

		public static final int PAGE_FULL = 50;   //적어 둘 수 있는 피해
		private int noted = 0;
		public int noted(){ return noted; }

		private boolean writes(){ return alignment == Alignment.ENEMY; }

		@Override
		protected boolean cripples() { return !writes(); }

		@Override
		public int damageRoll() {
			//붙으면 깃펜 대신 뼈만 남은 손으로 할큄
			return writes() && enemy != null && Dungeon.level.adjacent( pos, enemy.pos ) ? Random.NormalIntRange( 20, 28 ) : super.damageRoll();
		}

		@Override
		protected boolean canAttack( Char enemy ) {
			return writes() && Dungeon.level.adjacent( pos, enemy.pos ) || super.canAttack( enemy );
		}

		//물러나지 않고, 보이지 않으면 깃펜이 닿을 곳까지 다가감
		@Override
		protected boolean getCloser( int target ) {
			if (!writes() || state != HUNTING) return super.getCloser( target );
			int step = nextStep( target );
			if (step == -1) return false;
			move( step );
			return true;
		}

		@Override
		public void damage( int dmg, Object src ) {
			int before = HP;
			super.damage( dmg, src );
			int lost = before - HP;
			if (writes() && isAlive() && lost > 0 && noted < PAGE_FULL){
				noted = Math.min( PAGE_FULL, noted + lost );
				if (sprite != null && sprite.visible){
					sprite.showStatus( 0x8FA8FF, Messages.get( this, "noted", noted ) );
					sprite.emitter().burst( LibrarySprites.Page.BURST, 2 );
				}
			}
		}

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			//적어 둔 피해의 절반이 깃펜에 실림
			if (writes() && noted > 0 && !Dungeon.level.adjacent( pos, enemy.pos )){
				damage += Math.round( noted * 0.5f );
				noted = 0;
				if (enemy.sprite != null && enemy.sprite.visible){
					enemy.sprite.burst( 0xFF2A3A78, 8 );
					Sample.INSTANCE.play( Assets.Sounds.READ, 0.8f, 1.2f );
				}
			}
			return damage;
		}

		@Override
		public String description() {
			return super.description() + (noted > 0 && writes() ? "\n\n" + Messages.get( this, "page", noted ) : "");
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "noted", noted );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			noted = bundle.getInt( "noted" );
		}
	}

	//거대한 강화 개체는 넓은 자리에만 설 수 있음
	public static boolean fits( Char ch, int cell ){
		return !Char.hasProp( ch, Char.Property.LARGE ) || Dungeon.level.openSpace[cell];
	}

	// ───── 책벌레 (리퍼 악마 자리) ─────

	//foe 곁(두 칸 안)에서 서가에 붙은 빈칸. 벌레가 기어 나올 수 있는 곳
	private static int burrowExit( Mob me, int foe, int least, int most ){
		ArrayList<Integer> cells = new ArrayList<>();
		int closest = Integer.MAX_VALUE;
		int w = Dungeon.level.width(), fx = foe % w, fy = foe / w;
		//벽 너머나 잠긴 방의 서가는 빼고
		PathFinder.buildDistanceMap( foe, Dungeon.level.passable, most * 2 );
		for (int y = fy - most; y <= fy + most; y++) for (int x = fx - most; x <= fx + most; x++){
			if (x < 1 || y < 1 || x >= w - 1 || y >= Dungeon.level.height() - 1) continue;
			int c = x + y * w, d = Dungeon.level.distance( c, foe );
			if (d < least || d > closest || !Dungeon.level.passable[c] || Dungeon.level.avoid[c] || PathFinder.distance[c] == Integer.MAX_VALUE || Actor.findChar( c ) != null || !byShelf( c ) || !fits( me, c )) continue;
			if (d < closest){
				closest = d;
				cells.clear();
			}
			cells.add( c );
		}
		return cells.isEmpty() ? -1 : Random.element( cells );
	}

	private static boolean byShelf( int c ){
		for (int n : PathFinder.NEIGHBOURS8) if (Dungeon.level.insideMap( c + n ) && Dungeon.level.map[c + n] == Terrain.BOOKSHELF) return true;
		return false;
	}

	private static boolean hasShelves(){
		return Dungeon.level instanceof FireBan;
	}

	public static class Bookworm extends RipperDemon implements Erratic {

		private final AiState leap = HUNTING;   //서가가 없는 곳이나 아군일 때 (리퍼 악마의 도약)

		{
			spriteClass = LibrarySprites.Bookworm.class;
			properties.remove( Property.DEMONIC );
			properties.remove( Property.UNDEAD );

			HUNTING = new Burrowing();
		}

		private int exit = -1;
		private int burrowRest = 1;
		public int exit(){ return exit; }

		private boolean digs(){ return alignment == Alignment.ENEMY && hasShelves(); }

		@Override
		protected boolean act() {
			if (state != HUNTING || paralysed > 0) exit = -1;
			if (burrowRest > 0) burrowRest--;
			return super.act();
		}

		private class Burrowing extends Mob.Hunting {
			@Override
			public boolean act( boolean enemyInFOV, boolean justAlerted ) {
				if (!digs()) return leap.act( enemyInFOV, justAlerted );
				if (exit != -1){
					int to = exit;
					exit = -1;
					burrowRest = Random.IntRange( 4, 6 );
					//떠밀려 서가에서 떨어졌거나 묶였으면 파고들지 못함
					if (rooted || !byShelf( pos )) return super.act( enemyInFOV, justAlerted );
					emerge( to );
					return true;
				}
				if (enemy != null && enemyInFOV && burrowRest <= 0 && !rooted && !isCharmedBy( enemy )
						&& Dungeon.level.distance( pos, enemy.pos ) >= 3 && byShelf( pos )){
					int c = burrowExit( Bookworm.this, enemy.pos, 1, 2 );
					if (c != -1){
						exit = c;
						enemySeen = true;
						target = enemy.pos;
						float delay = ChampionStrike.fairDelay();
						spend( delay );
						if (Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[c]){
							GLog.w( Messages.get( Bookworm.this, "burrow" ) );
							GameScene.targetedCell( c, delay );
							((RipperSprite) sprite).leapPrep( c );
							LibrarySprites.pages( c, 3 );
							Dungeon.hero.interrupt();
						}
						return true;
					}
				}
				return super.act( enemyInFOV, justAlerted );
			}
		}

		private void emerge( int to ){
			if (Actor.findChar( to ) != null){
				int near = -1;
				for (int n : PathFinder.NEIGHBOURS8) if (Dungeon.level.passable[to + n] && Actor.findChar( to + n ) == null && byShelf( to + n ) && fits( this, to + n )) near = to + n;
				if (near == -1){
					spend( TICK );
					sprite.idle();
					return;
				}
				to = near;
			}
			boolean seen = Dungeon.level.heroFOV[pos] || Dungeon.level.heroFOV[to];
			if (Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( Speck.factory( Speck.DUST ), 4 );
			pos = to;
			sprite.place( pos );
			sprite.idle();
			sprite.visible = Dungeon.level.heroFOV[pos];
			if (seen){
				CellEmitter.get( pos ).burst( Speck.factory( Speck.DUST ), 5 );
				LibrarySprites.pages( pos, 5 );
				Sample.INSTANCE.play( Assets.Sounds.TRAMPLE, 1f, 0.8f );
			}
			Dungeon.level.occupyCell( this );
			//튀어나오면서 물어뜯음: 예고된 자리 곁을 벗어나면 닿지 않음
			if (enemy != null && enemy.isAlive() && Dungeon.level.adjacent( pos, enemy.pos )){
				if (hit( this, enemy, false )){
					Buff.affect( enemy, Bleeding.class ).set( 0.6f * damageRoll() );
					if (enemy.sprite != null) enemy.sprite.flash();
					Sample.INSTANCE.play( Assets.Sounds.HIT );
				} else if (enemy.sprite != null){
					enemy.sprite.showStatus( CharSprite.NEUTRAL, enemy.defenseVerb() );
					Sample.INSTANCE.play( Assets.Sounds.MISS );
				}
			}
			spend( TICK );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "exit", exit );
			bundle.put( "burrow_rest", burrowRest );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			exit = bundle.contains( "exit" ) ? bundle.getInt( "exit" ) : -1;
			burrowRest = bundle.getInt( "burrow_rest" );
		}
	}

	// ───── 좀먹은 서가 (악마 소환진 자리) ─────
	public static class WormNest extends DemonSpawner {
		{
			spriteClass = LibrarySprites.WormNest.class;
			properties.remove( Property.DEMONIC );
		}

		@Override
		protected Mob newSpawn() {
			return new Bookworm();
		}

		//서가는 모두 벌레 굴로 이어져 있음: 영웅에게서 네 칸 넘게 떨어진 가장 가까운 서가에서 기어 나옴
		@Override
		protected int spawnCell( ArrayList<Integer> around ) {
			if (hasShelves() && Dungeon.hero != null && Dungeon.hero.isAlive() && Dungeon.level.distance( pos, Dungeon.hero.pos ) > 5){
				int c = burrowExit( this, Dungeon.hero.pos, 5, 9 );
				if (c != -1){
					if (Dungeon.level.heroFOV[c]){
						GLog.w( Messages.get( this, "crawl" ) );
						LibrarySprites.pages( c, 6 );
						Sample.INSTANCE.play( Assets.Sounds.TRAMPLE, 1f, 0.8f );
						Dungeon.hero.interrupt();
					}
					return c;
				}
			}
			return super.spawnCell( around );
		}
	}

	// ───── 거니는 서가 (희귀, 2.5% + 책장인 척 숨어 있는 것) ─────
	public static class WalkingShelf extends Mob implements Erratic, ChampionStrike.Struck {
		{
			spriteClass = LibrarySprites.WalkingShelf.class;

			HP = HT = 180;
			defenseSkill = 10;
			viewDistance = Light.DISTANCE;

			EXP = 22;
			maxLvl = 28;

			baseSpeed = 0.5f;

			loot = Generator.Category.SCROLL;
			lootChance = 1f;

			HUNTING = new Topple();

			properties.add( Property.INORGANIC );
		}

		private int rest = 2;

		@Override
		public int damageRoll() { return Random.NormalIntRange( 26, 42 ); }

		@Override
		public int attackSkill( Char target ) { return 38; }

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 8, 20 ); }

		@Override
		protected boolean act() {
			if (rest > 0) rest--;
			return super.act();
		}

		@Override
		public int attackProc( Char enemy, int damage ) {
			damage = super.attackProc( enemy, damage );
			//맞은 적은 두 칸 밀려남
			if (enemy.isAlive() && !enemy.properties().contains( Property.IMMOVABLE )){
				Ballistica path = new Ballistica( pos, enemy.pos, Ballistica.STOP_TARGET );
				path = new Ballistica( path.collisionPos, path.path.get( path.path.size() - 1 ), Ballistica.PROJECTILE );
				WandOfBlastWave.throwChar( enemy, path, 2, false, false, this );
			}
			return damage;
		}

		//세 칸 안의 적에게는 앞으로 넘어지며 덮침 (예고). 덮친 뒤 몸을 일으키는 동안은 움직이지 못함
		private class Topple extends Mob.Hunting {
			@Override
			public boolean act( boolean enemyInFOV, boolean justAlerted ) {
				if (ChampionStrike.pending( WalkingShelf.this )){
					spend( TICK );
					return true;
				}
				if (rest <= 0 && enemyInFOV && enemy != null && alignment == Alignment.ENEMY && !isCharmedBy( enemy ) && Dungeon.level.distance( pos, enemy.pos ) <= 3){
					Ballistica b = new Ballistica( pos, enemy.pos, Ballistica.STOP_SOLID );
					ArrayList<Integer> cells = new ArrayList<>( b.subPath( 1, Math.min( 3, b.dist ) ) );
					if (cells.contains( enemy.pos )){
						enemySeen = true;
						target = enemy.pos;
						rest = Random.IntRange( 5, 6 );
						ChampionStrike.aim( WalkingShelf.this, ChampionStrike.Style.SHELF, cells, 34, 50, 0 );
						sprite.turnTo( pos, enemy.pos );
						((LibrarySprites.WalkingShelf) sprite).brace();
						if (sprite.visible) Sample.INSTANCE.play( Assets.Sounds.OPEN, 1f, 0.6f );
						spend( ChampionStrike.delay( WalkingShelf.this ) );
						return true;
					}
				}
				return super.act( enemyInFOV, justAlerted );
			}
		}

		@Override
		public void onStrike( boolean hit, int from ) {
			if (!isAlive()) return;
			spend( 2 * TICK );
			if (sprite != null && sprite.visible){
				((LibrarySprites.WalkingShelf) sprite).slam();
				LibrarySprites.pages( pos, 6 );
				PixelScene.shake( 2, 0.3f );
				Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.8f );
			}
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "rest", rest );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			rest = bundle.getInt( "rest" );
		}
	}

	// ───── 원시 정령 (도서관장이 불러냄) ─────
	//붙으면 때리고, 떨어져 있으면 가끔 예고한 뒤 저마다의 힘을 씀 (예고 칸은 ChampionStrike — 피할 칸이 언제나 하나 남음)
	public static abstract class Primal extends Mob {

		{
			HP = HT = 90;
			defenseSkill = 18;
			viewDistance = Light.DISTANCE;

			EXP = 0;
			maxLvl = -2;

			flying = true;
			state = HUNTING;

			properties.add( Property.INORGANIC );
			properties.add( Property.BOSS_MINION );

			immunities.add( AllyBuff.class );
		}

		private int rest = 2;

		protected abstract boolean unleash( Char foe );

		@Override
		public int damageRoll() { return Random.NormalIntRange( 18, 26 ); }

		@Override
		public int attackSkill( Char target ) { return 32; }

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 0, 10 ); }

		@Override
		protected boolean act() {
			if (paralysed <= 0 && ChampionStrike.pending( this )){
				spend( TICK );
				return true;
			}
			if (rest > 0) rest--;
			if (rest <= 0 && paralysed <= 0 && !keeperAims() && state == HUNTING && enemy != null && enemy.isAlive() && enemy.invisible <= 0
					&& fieldOfView != null && enemy.pos < fieldOfView.length && fieldOfView[enemy.pos]
					&& !Dungeon.level.adjacent( pos, enemy.pos ) && Dungeon.level.distance( pos, enemy.pos ) <= 7 && !isCharmedBy( enemy )){
				Char foe = enemy;
				if (unleash( foe )){
					rest = Random.IntRange( 5, 7 );
					if (sprite != null) sprite.turnTo( pos, foe.pos );
					spend( Math.max( ChampionStrike.delay( this ), aimedFor() ) );
					return true;
				}
			}
			return super.act();
		}

		private float aimedFor(){
			ChampionStrike s = buff( ChampionStrike.class );
			return s == null ? 0 : s.cooldown();
		}

		//도서관장이나 다른 정령이 겨누는 동안에는 겨누지 않음 (바닥의 예고는 한 번에 하나만)
		private boolean keeperAims(){
			for (Mob m : Dungeon.level.mobs) if ((m instanceof HeadLibrarian || m instanceof Primal) && m != this && ChampionStrike.pending( m )) return true;
			return false;
		}

		//주인이 쓰러지면 함께 흩어짐
		public void scatter(){
			if (sprite != null && Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( Speck.factory( Speck.WOOL ), 6 );
			HP = 0;
			die( null );
		}

		@Override
		public void die( Object cause ) {
			flying = false;
			super.die( cause );
		}

		@Override
		public void storeInBundle( Bundle bundle ) {
			super.storeInBundle( bundle );
			bundle.put( "rest", rest );
		}

		@Override
		public void restoreFromBundle( Bundle bundle ) {
			super.restoreFromBundle( bundle );
			rest = bundle.getInt( "rest" );
		}
	}

	//바람: 곧게 내지르는 돌풍, 맞으면 밀려남
	public static class Gale extends Primal {
		{
			spriteClass = LibrarySprites.Gale.class;
			HP = HT = 80;
			defenseSkill = 26;
			baseSpeed = 1.5f;
		}

		@Override
		protected boolean unleash( Char foe ) {
			Ballistica b = new Ballistica( pos, foe.pos, Ballistica.STOP_SOLID );
			ArrayList<Integer> line = new ArrayList<>( b.subPath( 1, Math.min( 8, b.dist ) ) );
			if (!line.contains( foe.pos )) return false;
			ChampionStrike.aim( this, ChampionStrike.Style.WIND, line, 14, 22, 0 ).push( pos, 2 );
			return true;
		}
	}

	//바위: 발밑에서 돌기둥이 솟음, 맞으면 불구
	public static class Boulder extends Primal {
		{
			spriteClass = LibrarySprites.Boulder.class;
			HP = HT = 130;
			defenseSkill = 10;
			flying = false;
		}

		@Override
		public int drRoll() { return super.drRoll() + Random.NormalIntRange( 4, 10 ); }

		@Override
		protected boolean unleash( Char foe ) {
			ArrayList<Integer> cells = new ArrayList<>();
			for (int n : PathFinder.NEIGHBOURS9) if (!Dungeon.level.solid[foe.pos + n]) cells.add( foe.pos + n );
			//도서관장의 룬 폭발과 같은 모양·같은 박자 (3x3, 두 턴 뒤)
			ChampionStrike.aim( this, ChampionStrike.Style.EARTH, cells, 16, 24, 1, HeadLibrarian.canDodge( cells, 1 ) );
			return true;
		}
	}

	//번개: 적이 선 자리에서 가로세로로 뻗는 벼락, 맞으면 취약
	public static class Bolt extends Primal {
		{
			spriteClass = LibrarySprites.Bolt.class;
		}

		@Override
		protected boolean unleash( Char foe ) {
			ArrayList<Integer> cells = new ArrayList<>();
			cells.add( foe.pos );
			for (int n : PathFinder.NEIGHBOURS4) for (int i = 1, c = foe.pos + n; i <= 3 && Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c]; i++, c += n) cells.add( c );
			ChampionStrike.aim( this, ChampionStrike.Style.STORM, cells, 14, 22, 0 );
			return true;
		}
	}

	// ───── 자리표 ─────

	public static void addRare( ArrayList<Class<? extends Mob>> rotation ){
		if (!rotation.isEmpty() && Random.Float() < 0.025f) rotation.set( Random.Int( rotation.size() ), WalkingShelf.class );
	}

	//층별 자리표 (원작 지옥과 같은 비율)
	public static ArrayList<Class<? extends Mob>> rotation( int depth ){
		ArrayList<Class<? extends Mob>> r = new ArrayList<>();
		switch (depth){
			case 21: default:
				r.add( Librarian.class ); r.add( Librarian.class ); r.add( Grimoire.class );
				break;
			case 22:
				r.add( Librarian.class ); r.add( Grimoire.class );
				break;
			case 23:
				r.add( Librarian.class ); r.add( Grimoire.class ); r.add( Grimoire.class ); r.add( Scribe.class );
				break;
			case 24: case 25:
				r.add( Librarian.class ); r.add( Grimoire.class ); r.add( Grimoire.class );
				r.add( Scribe.class ); r.add( Scribe.class ); r.add( Scribe.class );
				break;
		}
		return r;
	}
}
