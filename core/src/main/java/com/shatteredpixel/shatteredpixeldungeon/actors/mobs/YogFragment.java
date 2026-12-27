/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 보스: 요그제바 분체 - 시공의 힘으로 이 차원에 투사된 요그제바의 일면.
 *  가슴에 요그제바의 눈을 박은 날렵한 기동 기사. 위쪽에서 내려온 시공의 줄(머리·두 손목·두 무릎)에 매달려
 *  기괴한 목각인형처럼 움직임 (그림·동작은 YogFragmentSprite)
 *
 *  12-28 개편 (사용자 요청): 모든 공격을 ChampionStrike 예고로 — 빛깔이 뜻을 가짐: 붉은 칸 = 칼, 보라 칸 = 시공의 빛, 주황 칸 = 내리꽂기·무너질 바닥.
 *   모양은 한눈에 읽히는 줄·부채꼴·십자·마름모만 쓰고, 한 번에 하나씩, 터진 뒤에는 반격할 틈(pace)을 둠
 *
 *  1페이즈 (100~50%, 드워프 제왕의 방을 닮은 막힌 방) - 투구를 쓴 사람 모습 (그림은 fragment/human.py)
 *   - 돌진 베기(줄) · 시공 화살(줄, 느려짐) · 반월 베기(부채꼴) · 도약 내리꽂기(십자) · 시간의 원
 *  변신 (50%): 줄에 매달려 떠오르고 방의 벽이 무너지며 큰 기사가 됨 (컷씬 levels/FragmentShift)
 *  2페이즈 (50~0%, 돌 난간으로 두른 큰 바닥, 그 너머는 허공)
 *   - 대검 휩쓸기(넓은 부채꼴) · 포격(세 줄 폭, 두 걸음 틈) · 십자 참격(＋ 다음 ×) · 내리꽂기(마름모, 두 걸음 틈) · 바닥 붕괴(끝자락 한 덩어리) · 시간의 원
 *   - 분열 (25%, 한 번): 시공의 틈으로 숨어 무적이 되고, 균열 발판에 지나온 보스의 '메아리' 둘(도전 셋)이 맺힘.
 *     모두 쓰러뜨리면 아뮬렛의 빛이 가지를 끊고 분체가 돌아옴 (한 번에 체력 구간을 건너뛰지 않음). 그 뒤로는 틈이 짧고 휩쓸기가 두 번 이어짐
 *  - 쓰러지면 남은 가지가 모두 걷히고 이차원의 봉인이 풀림 → 아뮬렛을 들고 지상으로 역행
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
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.Blob;
import com.shatteredpixel.shatteredpixeldungeon.actors.blobs.TimeField;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Amok;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Frost;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.LockedFloor;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Paralysis;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Sleep;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Slow;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Vertigo;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.Lightning;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.TimeCircle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionChapter;
import com.shatteredpixel.shatteredpixeldungeon.levels.FragmentShift;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.YogFragmentSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.ui.BossHealthBar;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Collections;

public class YogFragment extends Mob implements ChampionStrike.Struck {

	{
		spriteClass = YogFragmentSprite.class;

		HP = HT = stronger() ? 1300 : 1000;
		EXP = 60;
		defenseSkill = 30;
		viewDistance = 20;
		flying = true;

		properties.add( Property.BOSS );
		properties.add( Property.DEMONIC );
		properties.add( Property.IMMOVABLE );
		properties.add( Property.STATIC );

		state = PASSIVE;
	}

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	//0: 막힌 방, 1 이상: 벽이 무너진 큰 방
	private int phase = 0;
	//변신하는 중 (무적)
	private boolean breaking = false;
	private int splitsDone = 0;
	private boolean splitting = false;
	private boolean awake = false;

	// ── 기술 ──
	private static final int DASH = 0, ARROW = 1, SWEEP = 2, LEAP = 3, CROSS = 4, CANNON = 5, FIELD = 6, BREAK = 7;

	private int move = -1, last = -1;
	private int rest = 2;            //다음 기술까지 남은 턴
	private boolean spent = false;   //막 터뜨림: 한 턴은 숨을 고름 (피한 영웅이 되받아칠 틈)
	private int combo = 0;           //이어지는 박자
	private int aimAt = -1;          //겨눈 자리 (그림이 바라볼 곳)
	private boolean slant = false;   //십자 참격: 빗금 차례인지
	private int fieldCD = 6;
	private int collapseCD = 4;
	private int[] collapseCells = null;

	private boolean bladeWarned, riftWarned, quakeWarned, fieldWarned, collapseWarned;

	public boolean splitting(){
		return splitting;
	}

	public boolean breaking(){
		return breaking;
	}

	//투구를 쓴 사람 모습인지 (벽을 부수고 변신하기 전)
	public boolean human(){
		return phase == 0;
	}

	//겨누는 동안의 자세
	public enum Stance { NONE, CROUCH, AIM, BLADE, RAISED }

	public Stance stance(){
		if (collapseCells != null) return Stance.RAISED;
		if (!ChampionStrike.pending( this )) return Stance.NONE;
		switch (move){
			case DASH:                return Stance.CROUCH;
			case ARROW: case CANNON:  return Stance.AIM;
			case LEAP:                return Stance.RAISED;
			case SWEEP: case CROSS:   return Stance.BLADE;
			default:                  return Stance.NONE;
		}
	}

	private YogFragmentSprite knight(){
		return sprite instanceof YogFragmentSprite ? (YogFragmentSprite) sprite : null;
	}

	private DimensionBossLevel level(){
		return Dungeon.level instanceof DimensionBossLevel ? (DimensionBossLevel) Dungeon.level : null;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment && !(ch instanceof BossEcho);
	}

	//지금 싸울 수 있는 바닥 (벽이 무너지기 전에는 방 안만)
	private boolean playable( int c ){
		DimensionBossLevel lv = level();
		return lv != null ? lv.playable( c ) : (c >= 0 && c < Dungeon.level.length() && Dungeon.level.passable[c]);
	}

	//벽이 무너지기 전인가
	private boolean roomPhase(){
		DimensionBossLevel lv = level();
		return lv != null && !lv.isOpened() && phase == 0;
	}

	// ── 깨어남 ──

	public void awaken(){
		if (awake) return;
		awake = true;
		state = HUNTING;
		BossHealthBar.assignBoss( this );
		//틈에서 기사의 몸이 맞춰지며 나타남
		if (knight() != null) knight().materialize();
		yell( Messages.get( this, "notice" ) );
		rest = 2;
		branches( null );
	}

	@Override
	public void notice() {
		super.notice();
		if (awake && !BossHealthBar.isAssigned()) BossHealthBar.assignBoss( this );
	}

	// ── 능력치 ──

	@Override
	public int damageRoll() {
		return stronger() ? Random.NormalIntRange( 20, 32 ) : Random.NormalIntRange( 18, 28 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 45;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 12 );
	}

	//사람 모습일 때만 걸어서 다가옴
	@Override
	protected boolean getCloser( int target ) {
		return human() && super.getCloser( target );
	}

	@Override
	protected boolean getFurther( int target ) {
		return false;
	}

	@Override
	public boolean isInvulnerable( Class effect ) {
		return splitting || breaking || !awake || super.isInvulnerable( effect );
	}

	//체력 구간: 막힌 방에서는 50%(벽을 부수고 나감), 큰 방에서는 25%(분열, 한 번)
	private int threshold(){
		if (roomPhase()) return Math.round( HT / 2f );
		if (splitsDone == 0) return Math.round( HT / 4f );
		return -1;
	}

	@Override
	public void damage( int dmg, Object src ) {
		if (!awake){
			DimensionBossLevel lv = level();
			if (lv != null && !lv.locked) return;
			awaken();
		}
		if (splitting || breaking){
			if (sprite != null && sprite.visible) sprite.showStatus( CharSprite.POSITIVE, Messages.get( this, "invulnerable" ) );
			return;
		}

		int t = threshold();
		boolean room = roomPhase();
		//한 번에 체력 구간을 건너뛰지 않음
		if (t > 0 && HP - dmg < t) dmg = Math.max( 0, HP - t );

		int pre = HP;
		super.damage( dmg, src );

		LockedFloor lock = Dungeon.hero.buff( LockedFloor.class );
		if (lock != null && src != null && !isImmune( src.getClass() ) && !isInvulnerable( src.getClass() )){
			lock.addTime( (pre - HP) * 0.5f );
		}

		if (pre > HP && isAlive() && knight() != null) knight().flinch();

		if (t > 0 && isAlive() && HP <= t){
			HP = t;
			if (room) startBreakout();
			else startSplit();
		}
		if (HP <= HT / 2 && !BossHealthBar.isBleeding() && isAlive()){
			BossHealthBar.bleed( true );
			DimensionBossLevel lv = level();
			if (lv != null) lv.playLevelMusicLater();
		}
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		if (!awake){
			spend( TICK );
			return true;
		}

		if (breaking) return doBreakout();

		if (splitting){
			if (echoesAlive() == 0){
				endSplit();
			}
			spend( TICK );
			return true;
		}

		//예전 저장: 벽이 이미 무너진 곳이면 큰 기사로
		if (phase == 0 && !roomPhase()){
			phase = 1;
			if (knight() != null) knight().transform( false );
		}

		if (ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}
		if (collapseCells != null){
			doCollapse();
			spend( TICK );
			return true;
		}

		if (fieldCD > 0) fieldCD--;
		if (collapseCD > 0) collapseCD--;

		Char h = Dungeon.hero;
		boolean see = h != null && h.isAlive() && fieldOfView[h.pos] && h.invisible <= 0;
		if (see){
			enemy = h;
			target = h.pos;
		}

		//막 터뜨린 참에는 바로 베지 않음 (피한 자리가 곁이어도)
		if (spent && combo <= 0){
			spent = false;
			spend( TICK );
			return true;
		}
		spent = false;

		//이어지는 박자
		if (combo > 0 && see){
			combo--;
			if (move == CROSS){
				slant = !slant;
				if (cross()) return true;
			} else if (move == SWEEP && Dungeon.level.distance( pos, h.pos ) <= 3){
				if (sweep( h )) return true;
			}
		}
		combo = 0;

		//기술 사이의 틈: 곁에 있으면 베고, 사람 모습이면 한 걸음 다가옴
		if (rest > 0 || !see){
			if (rest > 0) rest--;
			if (see && Dungeon.level.adjacent( pos, h.pos )) return doAttack( h );
			if (see && human() && !rooted){
				int old = pos;
				if (getCloser( h.pos )){
					spend( 1 / speed() );
					return moveSprite( old, pos );
				}
			}
			spend( TICK );
			return true;
		}

		//큰 기사가 멀리 있으면 영웅 가까이로 미끄러져 옴 (공격 아님)
		if (!human() && Dungeon.level.distance( pos, h.pos ) >= 6 && Random.Int( 2 ) == 0 && glide( h )){
			spend( TICK );
			return true;
		}

		float[] w = weights( h );
		for (int tries = 0; tries < 5; tries++){
			if (last >= 0 && tries < 2) w[last] *= 0.12f;
			float sum = 0;
			for (float v : w) sum += v;
			if (sum <= 0) break;
			int m = Random.chances( w );
			if (m < 0) break;
			move = m;
			combo = 0;
			if (use( m, h )){
				last = m;
				rest = pace();
				return true;
			}
			w[m] = 0;
		}

		if (Dungeon.level.adjacent( pos, h.pos )) return doAttack( h );
		spend( TICK );
		return true;
	}

	//기술 사이에 두는 턴
	private int pace(){
		if (human()) return stronger() ? 1 : 2;
		return splitsDone > 0 || stronger() ? 1 : 2;
	}

	private float[] weights( Char h ){
		float[] w = new float[8];
		int d = Dungeon.level.distance( pos, h.pos );
		if (human()){
			w[DASH] = d >= 2 ? 3 : 0.6f;
			w[ARROW] = d >= 2 ? 2.4f : 0.8f;
			w[SWEEP] = d <= 2 ? 3 : 0;
			w[LEAP] = d >= 2 ? 1.8f : 0.6f;
		} else {
			w[SWEEP] = d <= 3 ? 3 : 0;
			w[CANNON] = d >= 2 ? 2.6f : 0.8f;
			w[CROSS] = 1.8f;
			w[LEAP] = 2;
			w[BREAK] = collapseCD <= 0 ? 4 : 0;
		}
		w[FIELD] = fieldCD <= 0 && level() != null ? 4 : 0;
		return w;
	}

	private boolean use( int m, Char h ){
		switch (m){
			case DASH:     return dash( h );
			case ARROW:    return arrow( h );
			case SWEEP:
				if (!human() && splitsDone > 0) combo = 1;
				return sweep( h );
			case LEAP:     return leap( h );
			case CROSS:
				combo = 1;
				slant = Random.Int( 2 ) == 0;
				return cross();
			case CANNON:   return cannon( h );
			case FIELD:
				drawFields( h );
				spend( TICK );
				return true;
			case BREAK:
				if (!aimCollapse()) return false;
				spend( TICK );
				return true;
		}
		return false;
	}

	// ── 겨눔 (한 박자 뒤 ChampionStrike가 터뜨리고 onStrike로 알려 줌) ──

	private ChampionStrike aim( ChampionStrike.Style style, ArrayList<Integer> cells, int min, int max, float extra, int at ){
		for (int i = cells.size() - 1; i >= 0; i--) if (!playable( cells.get( i ) )) cells.remove( i );
		if (cells.isEmpty()) return null;
		aimAt = at;
		ChampionStrike s = ChampionStrike.aim( this, style, cells, stronger() ? Math.round( min * 1.15f ) : min, stronger() ? Math.round( max * 1.15f ) : max, extra, extra >= 1 );
		spend( ChampionStrike.delay( this ) + extra );
		if (knight() != null) knight().ready( at );
		return s;
	}

	//처음 쓰는 빛깔마다 뜻을 알려 줌
	private void hint( int kind ){
		if (kind == 0 && !bladeWarned){
			bladeWarned = true;
			GLog.w( Messages.get( this, "blade_warn" ) );
		} else if (kind == 1 && !riftWarned){
			riftWarned = true;
			GLog.w( Messages.get( this, "rift_warn" ) );
		} else if (kind == 2 && !quakeWarned){
			quakeWarned = true;
			GLog.w( Messages.get( this, "quake_warn" ) );
		}
	}

	private void call( String key ){
		if (sprite != null && (sprite.visible || Dungeon.level.heroFOV[pos])) sprite.showStatus( CharSprite.WARNING, Messages.get( this, key ) );
	}

	//나에게서 to를 지나 len칸까지 곧은 줄
	private ArrayList<Integer> line( int from, int to, int len ){
		ArrayList<Integer> out = new ArrayList<>();
		if (from == to) return out;
		Ballistica b = new Ballistica( from, to, Ballistica.STOP_SOLID | Ballistica.IGNORE_SOFT_SOLID );
		for (int c : b.subPath( 1, Math.min( b.dist, len ) )){
			if (!playable( c )) break;
			out.add( c );
		}
		return out;
	}

	//돌진 베기: 영웅을 지나 두 칸 더, 줄을 따라 베고 지나감
	private boolean dash( Char h ){
		ArrayList<Integer> path = line( pos, h.pos, Dungeon.level.distance( pos, h.pos ) + 3 );
		if (path.size() < 2) return false;
		ChampionStrike s = aim( ChampionStrike.Style.STEEL, new ArrayList<>( path ), 17, 25, 0, h.pos );
		if (s == null) return false;
		s.dash( path, false );
		call( "dash" );
		hint( 0 );
		return true;
	}

	//시공 화살: 영웅을 지나 벽까지 한 줄 (도전: 양옆으로 벌어진 두 줄 더)
	private boolean arrow( Char h ){
		ArrayList<Integer> cells = line( pos, h.pos, 20 );
		if (cells.isEmpty()) return false;
		if (stronger()) for (int side = -1; side <= 1; side += 2) cells.addAll( line( pos, turned( h.pos, side * 32 ), 20 ) );
		ChampionStrike s = aim( ChampionStrike.Style.RIFT, cells, 15, 23, 0, h.pos );
		if (s == null) return false;
		s.hex( Slow.class, 2f );
		call( "arrow" );
		hint( 1 );
		return true;
	}

	//나를 가운데로 to를 돌린 자리
	private int turned( int to, float degrees ){
		int w = Dungeon.level.width();
		double a = Math.atan2( to / w - pos / w, to % w - pos % w ) + Math.toRadians( degrees );
		int x = (int) Math.round( pos % w + Math.cos( a ) * 6 ), y = (int) Math.round( pos / w + Math.sin( a ) * 6 );
		return Math.max( 0, Math.min( w - 1, x ) ) + Math.max( 0, Math.min( Dungeon.level.height() - 1, y ) ) * w;
	}

	//베기: 앞으로 펼친 부채꼴 (사람 두 칸, 큰 기사 세 칸)
	private boolean sweep( Char h ){
		int range = human() ? 2 : 3, w = Dungeon.level.width();
		double a = Math.atan2( h.pos / w - pos / w, h.pos % w - pos % w );
		ArrayList<Integer> cells = new ArrayList<>();
		for (int dy = -range; dy <= range; dy++) for (int dx = -range; dx <= range; dx++){
			if (dx == 0 && dy == 0) continue;
			int x = pos % w + dx, y = pos / w + dy;
			if (x < 1 || y < 1 || x >= w - 1 || y >= Dungeon.level.height() - 1 || dx * dx + dy * dy > (range + 0.4f) * (range + 0.4f)) continue;
			double off = Math.abs( Math.atan2( dy, dx ) - a );
			if (off > Math.PI) off = 2 * Math.PI - off;
			if (off <= Math.toRadians( human() ? 70 : 75 )) cells.add( x + y * w );
		}
		ChampionStrike s = aim( ChampionStrike.Style.STEEL, cells, human() ? 18 : 22, human() ? 26 : 31, 0, h.pos );
		if (s == null) return false;
		s.push( pos, human() ? 1 : 2 );
		call( "sweep" );
		hint( 0 );
		return true;
	}

	//내리꽂기: 영웅이 선 자리로 솟구쳐 떨어짐. 사람 = 십자(팔 두 칸), 큰 기사 = 마름모(두 칸, 두 걸음 틈)
	private boolean leap( Char h ){
		int w = Dungeon.level.width();
		ArrayList<Integer> cells = new ArrayList<>();
		for (int dy = -2; dy <= 2; dy++) for (int dx = -2; dx <= 2; dx++){
			boolean in = human() ? dx == 0 || dy == 0 : Math.abs( dx ) + Math.abs( dy ) <= 2;
			int x = h.pos % w + dx, y = h.pos / w + dy;
			if (in && x > 0 && y > 0 && x < w - 1 && y < Dungeon.level.height() - 1) cells.add( x + y * w );
		}
		ChampionStrike s = aim( ChampionStrike.Style.QUAKE, cells, human() ? 17 : 23, human() ? 25 : 32, human() ? 0 : 1, h.pos );
		if (s == null) return false;
		s.leap( h.pos ).push( h.pos, human() ? 0 : 1 );
		call( "leap" );
		hint( 2 );
		return true;
	}

	//십자 참격: 나에게서 뻗는 네 줄. 곧은 십자와 빗금 십자가 번갈아
	private boolean cross(){
		int w = Dungeon.level.width();
		ArrayList<Integer> cells = new ArrayList<>();
		for (int n : slant ? new int[]{ -w - 1, -w + 1, w - 1, w + 1 } : new int[]{ -w, -1, 1, w }){
			for (int i = 0, c = pos + n; i < 14 && playable( c ); i++, c += n) cells.add( c );
		}
		ChampionStrike s = aim( ChampionStrike.Style.RIFT, cells, 17, 25, 0, enemy != null ? enemy.pos : pos + 1 );
		if (s == null) return false;
		if (combo > 0) call( "cross" );
		hint( 1 );
		return true;
	}

	//포격: 영웅을 지나는 세 칸 폭의 줄 (두 걸음 틈)
	private boolean cannon( Char h ){
		ArrayList<Integer> mid = line( pos, h.pos, 24 );
		if (mid.isEmpty()) return false;
		int w = Dungeon.level.width(), dx = h.pos % w - pos % w, dy = h.pos / w - pos / w;
		boolean flat = Math.abs( dx ) >= Math.abs( dy );
		java.util.LinkedHashSet<Integer> cells = new java.util.LinkedHashSet<>( mid );
		for (int c : mid){
			cells.add( c + (flat ? w : 1) );
			cells.add( c - (flat ? w : 1) );
		}
		cells.remove( pos );
		ChampionStrike s = aim( ChampionStrike.Style.RIFT, new ArrayList<>( cells ), 21, 30, 1, h.pos );
		if (s == null) return false;
		s.hex( Slow.class, 2f );
		call( "cannon" );
		hint( 1 );
		return true;
	}

	//터지는 순간의 그림
	@Override
	public void onStrike( boolean hit, int from ){
		spent = true;
		if (hit && Dungeon.hero != null){
			Statistics.qualifiedForBossChallengeBadge = false;
			if (Statistics.bossScores.length > 5) Statistics.bossScores[5] -= 100;
		}
		YogFragmentSprite k = knight();
		if (k == null || k.parent == null) return;
		switch (move){
			case SWEEP:
				k.slash( aimAt );
				break;
			case ARROW: {
				ArrayList<Integer> ends = new ArrayList<>();
				ArrayList<Integer> l = line( pos, aimAt, 20 );
				if (!l.isEmpty()) ends.add( l.get( l.size() - 1 ) );
				if (stronger()) for (int side = -1; side <= 1; side += 2){
					l = line( pos, turned( aimAt, side * 32 ), 20 );
					if (!l.isEmpty()) ends.add( l.get( l.size() - 1 ) );
				}
				k.shoot( aimAt, ends );
				break;
			}
			case CANNON: {
				ArrayList<Integer> l = line( pos, aimAt, 24 );
				k.blast( aimAt, l.isEmpty() ? aimAt : l.get( l.size() - 1 ) );
				break;
			}
			case CROSS: {
				int w = Dungeon.level.width();
				ArrayList<Integer> ends = new ArrayList<>();
				for (int n : slant ? new int[]{ -w - 1, -w + 1, w - 1, w + 1 } : new int[]{ -w, -1, 1, w }){
					int c = pos;
					for (int i = 0; i < 14 && playable( c + n ); i++) c += n;
					if (c != pos) ends.add( c );
				}
				k.crossCut( ends );
				break;
			}
			case LEAP:
				if (from == pos) k.slamStrike();   //제자리에 내리꽂음 (옮겨 갔으면 lunge가 그림)
				break;
		}
	}

	@Override
	protected boolean canAttack( Char enemy ) {
		return enemy != null && Dungeon.level.adjacent( pos, enemy.pos );
	}

	//영웅에게서 두세 칸 떨어진 곳으로 미끄러져 옴
	private boolean glide( Char h ){
		ArrayList<Integer> cand = new ArrayList<>();
		int w = Dungeon.level.width();
		for (int dy = -3; dy <= 3; dy++) for (int dx = -3; dx <= 3; dx++){
			if (Math.max( Math.abs( dx ), Math.abs( dy ) ) < 2) continue;
			int x = h.pos % w + dx, y = h.pos / w + dy;
			if (x < 2 || y < 2 || x >= w - 2 || y >= Dungeon.level.height() - 2) continue;
			int c = x + y * w;
			if (playable( c ) && Actor.findChar( c ) == null && Dungeon.level.distance( pos, c ) >= 2) cand.add( c );
		}
		if (cand.isEmpty()) return false;
		int to = Random.element( cand ), from = pos;
		move( to, false );
		if (knight() != null && knight().parent != null) knight().dash( from, to );
		else if (sprite != null) sprite.place( to );
		branches( null );
		return true;
	}

	//네 균열 발판에서 분체로 이어진 힘의 가지 (보랏빛 번개)
	private void branches( int[] only ){
		if (sprite == null || sprite.parent == null) return;
		ArrayList<Lightning.Arc> arcs = new ArrayList<>();
		int[] from = only != null ? only : (level() != null ? level().riftCells() : new int[0]);
		for (int r : from){
			if (r == pos) continue;
			if (!Dungeon.level.heroFOV[r] && !Dungeon.level.heroFOV[pos]) continue;
			arcs.add( new Lightning.Arc( DungeonTilemap.raisedTileCenterToWorld( r ),
					knight() != null ? knight().destinationEye() : sprite.center() ) );
		}
		if (arcs.isEmpty()) return;
		sprite.parent.add( new Lightning( arcs, null ) );
	}

	// ── 분열 ──

	private int echoesAlive(){
		int n = 0;
		for (Mob m : Dungeon.level.mobs){
			if (m instanceof BossEcho && m.isAlive()) n++;
		}
		return n;
	}

	private void startSplit(){
		splitting = true;
		splitsDone++;
		cancel();

		yell( Messages.get( this, "split" ) );
		GLog.w( Messages.get( this, "split_hint" ) );
		if (knight() != null) knight().vanish();
		else if (Dungeon.level.heroFOV[pos]) CellEmitter.get( pos ).burst( ShadowParticle.UP, 20 );
		Sample.INSTANCE.play( Assets.Sounds.CURSED );

		DimensionBossLevel lv = level();
		if (lv == null) return;

		ArrayList<Integer> rifts = new ArrayList<>();
		for (int r : lv.riftCells()) rifts.add( r );
		Collections.shuffle( rifts, new java.util.Random( Random.Long() ) );

		ArrayList<BossEcho.Kind> pool = new ArrayList<>();
		Collections.addAll( pool, BossEcho.Kind.GOO, BossEcho.Kind.TENGU, BossEcho.Kind.CAVES,
				BossEcho.Kind.KING, BossEcho.Kind.HALLS );
		Collections.shuffle( pool, new java.util.Random( Random.Long() ) );

		int n = stronger() ? 3 : 2;
		ArrayList<Integer> used = new ArrayList<>();
		for (int i = 0; i < n && i < pool.size(); i++){
			int anchor = -1;
			for (int r : rifts){
				if (used.contains( r )) continue;
				anchor = r;
				break;
			}
			if (anchor == -1) break;
			used.add( anchor );
			int cell = freeNear( lv, anchor );
			if (cell == -1) continue;

			BossEcho e = new BossEcho();
			e.setup( pool.get( i ), anchor );
			e.pos = cell;
			e.state = e.HUNTING;
			GameScene.add( e );
			e.beckon( Dungeon.hero.pos );
			if (Dungeon.level.heroFOV[cell]){
				CellEmitter.get( cell ).burst( ShadowParticle.UP, 12 );
			}
			e.speak();
		}
		int[] us = new int[used.size()];
		for (int i = 0; i < us.length; i++) us[i] = used.get( i );
		branches( us );
	}

	private int freeNear( DimensionBossLevel lv, int anchor ){
		if (lv.playable( anchor ) && Actor.findChar( anchor ) == null) return anchor;
		for (int nb : com.watabou.utils.PathFinder.NEIGHBOURS8){
			int c = anchor + nb;
			if (lv.playable( c ) && Actor.findChar( c ) == null) return c;
		}
		return lv.nearestPlatform( anchor );
	}

	//메아리 하나가 쓰러졌을 때: 아뮬렛의 빛이 그 가지를 끊음
	public void onEchoDefeated( BossEcho e ){
		if (Dungeon.hero != null && Dungeon.hero.isAlive() && e.anchor() >= 0){
			int to = e.anchor();
			if (Dungeon.level.heroFOV[to] || Dungeon.level.heroFOV[Dungeon.hero.pos]){
				Beam beam = new Beam.LightRay( DungeonTilemap.raisedTileCenterToWorld( Dungeon.hero.pos ),
						DungeonTilemap.raisedTileCenterToWorld( to ) );
				beam.hardlight( 1f, 0.95f, 0.7f );
				GameScene.effect( beam );
				CellEmitter.get( to ).burst( Speck.factory( Speck.LIGHT ), 10 );
			}
			Sample.INSTANCE.play( Assets.Sounds.LIGHTNING, 0.6f, 1.4f );
		}
		GLog.p( Messages.get( this, "branch_cut" ) );
	}

	private void endSplit(){
		splitting = false;
		phase = Math.max( 1, phase );
		if (knight() != null) knight().materialize();
		else if (sprite != null) sprite.alpha( 1f );
		yell( Messages.get( this, "return_2" ) );
		rest = 2;
		fieldCD = 4;
		collapseCD = 3;
		branches( null );
	}

	//겨누던 것을 모두 거둠
	private void cancel(){
		for (ChampionStrike s : buffs( ChampionStrike.class ).toArray( new ChampionStrike[0] )) s.detach();
		collapseCells = null;
		combo = 0;
		move = -1;
		com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell.clear();
	}

	// ── 변신 (50%): 줄에 매달려 떠오르고, 방의 벽이 무너지며 큰 기사가 됨 ──

	private void startBreakout(){
		breaking = true;
		cancel();
		yell( Messages.get( this, "breakout" ) );
		if (knight() != null) knight().rage();
		PixelScene.shake( 2, 1f );
		Sample.INSTANCE.play( Assets.Sounds.CURSED );
		Sample.INSTANCE.play( Assets.Sounds.CHALLENGE, 0.8f, 0.6f );
		if (Dungeon.hero != null) Dungeon.hero.interrupt();
	}

	//컷씬을 틀고 끝날 때까지 기다림. 화면이 없으면 바로 끝냄
	private boolean doBreakout(){
		if (level() != null && knight() != null && knight().parent != null && FragmentShift.start( this )) return false;
		finishBreakout();
		spend( TICK );
		return true;
	}

	//방 가운데로 (변신할 자리)
	public void toCenter(){
		DimensionBossLevel lv = level();
		if (lv == null || pos == lv.centerCell()) return;
		int to = lv.centerCell();
		if (Actor.findChar( to ) != null){
			to = -1;
			for (int n : com.watabou.utils.PathFinder.NEIGHBOURS8){
				int c = lv.centerCell() + n;
				if (lv.playable( c ) && Actor.findChar( c ) == null){ to = c; break; }
			}
			if (to == -1 || to == pos) return;
		}
		int from = pos;
		move( to, false );
		if (knight() != null && knight().parent != null) knight().dash( from, to );
		else if (sprite != null) sprite.place( to );
	}

	//큰 기사의 모습으로 (그림은 컷씬이 부름)
	public void grow(){
		phase = 1;
		rest = 2;
		fieldCD = 5;
		collapseCD = 3;
	}

	public void finishBreakout(){
		DimensionBossLevel lv = level();
		if (lv != null) for (int w = 0; w < 3; w++) lv.crumbleWave( w );
		if (human()){
			grow();
			if (knight() != null) knight().transform( false );
		}
		breaking = false;
		if (knight() != null && !knight().isMoving) knight().idle();
		yell( Messages.get( this, "opened" ) );
		branches( null );
	}

	//컷씬이 끝나 차례를 넘김
	public void resume(){
		spend( TICK );
		next();
	}

	// ── 시간의 원 ──

	private void drawFields( Char target ){
		DimensionBossLevel lv = level();
		if (lv == null) return;
		fieldCD = stronger() ? 8 : 10;
		int turns = 8;

		//느린 원: 영웅 근처
		ArrayList<Integer> near = new ArrayList<>();
		for (int i = 0; i < lv.length(); i++){
			if (lv.playable( i ) && lv.distance( i, target.pos ) <= 1) near.add( i );
		}
		if (!near.isEmpty()) seedCircle( lv, Random.element( near ), TimeField.Slow.class, turns );
		if (!fieldWarned){
			fieldWarned = true;
			GLog.w( Messages.get( this, "fields_warn" ) );
		}

		//빠른 원: 조금 떨어진 발판
		ArrayList<Integer> far = new ArrayList<>();
		for (int i = 0; i < lv.length(); i++){
			int d = lv.distance( i, target.pos );
			if (lv.playable( i ) && d >= 3 && d <= 6) far.add( i );
		}
		if (!far.isEmpty()) seedCircle( lv, Random.element( far ), TimeField.Fast.class, turns );
		if (knight() != null) knight().castFields();

		Sample.INSTANCE.play( Assets.Sounds.TELEPORT, 0.6f, 0.7f );
	}

	private void seedCircle( DimensionBossLevel lv, int c, Class<? extends TimeField> type, int turns ){
		TimeCircle.draw( c, type == TimeField.Fast.class );
		for (int i = 0; i < lv.length(); i++){
			if (lv.playable( i ) && lv.distance( i, c ) <= 1){
				GameScene.add( Blob.seed( i, turns, type ) );
			}
		}
	}

	// ── 발판 붕괴 ──

	private boolean aimCollapse(){
		DimensionBossLevel lv = level();
		if (lv == null) return false;
		//가운데에서 먼 칸부터, 영웅이 방으로 돌아올 길은 끊지 않음
		int[] pick = lv.pickCollapse( stronger() ? 10 : 7 );
		if (pick.length == 0) return false;
		collapseCells = pick;
		if (knight() != null) knight().slamRaise( pick[0] );
		for (int c : collapseCells){
			GameScene.targetedCell( c, ChampionStrike.Style.QUAKE.color, 1f );
			if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).start( Speck.factory( Speck.ROCK ), 0.4f, 2 );
		}
		if (!collapseWarned){
			collapseWarned = true;
			GLog.w( Messages.get( this, "collapse_warn" ) );
		}
		collapseCD = stronger() ? 5 : 7;
		Sample.INSTANCE.play( Assets.Sounds.ROCKS, 0.4f, 1.4f );
		Dungeon.hero.interrupt();
		return true;
	}

	private void doCollapse(){
		int[] cells = collapseCells;
		collapseCells = null;
		if (knight() != null) knight().slamStrike();
		DimensionBossLevel lv = level();
		if (lv != null && cells != null) lv.collapse( cells );
	}

	// ── 죽음 ──

	@Override
	public void die( Object cause ) {
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof BossEcho && m.isAlive()) m.die( cause );
		}

		GameScene.bossSlain();
		if (Statistics.bossScores.length > 5) Statistics.bossScores[5] += 5000;

		super.die( cause );

		yell( Messages.get( this, "defeated" ) );

		DimensionBossLevel lv = level();
		if (lv != null){
			lv.onFragmentDefeated();
		} else {
			DimensionChapter.onFragmentDefeated();
		}
	}

	{
		immunities.add( Charm.class );
		immunities.add( Terror.class );
		immunities.add( Amok.class );
		immunities.add( Sleep.class );
		immunities.add( Paralysis.class );
		immunities.add( Frost.class );
		immunities.add( Vertigo.class );
		immunities.add( Corruption.class );
	}

	// ── 저장 ──

	private static final String PHASE = "phase";
	private static final String SPLITS = "splits";
	private static final String SPLITTING = "splitting";
	private static final String AWAKE = "awake";
	private static final String SKILL = "skill";
	private static final String CDS = "cds";
	private static final String COLLAPSE = "collapse";
	private static final String WARNED = "warned";
	private static final String BREAKING = "breaking";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( PHASE, phase );
		bundle.put( SPLITS, splitsDone );
		bundle.put( SPLITTING, splitting );
		bundle.put( AWAKE, awake );
		bundle.put( SKILL, new int[]{ move, last, rest, combo, aimAt, slant ? 1 : 0 } );
		bundle.put( CDS, new int[]{ 0, 0, fieldCD, collapseCD } );
		if (collapseCells != null) bundle.put( COLLAPSE, collapseCells );
		bundle.put( WARNED, new boolean[]{ bladeWarned, fieldWarned, collapseWarned, riftWarned, quakeWarned } );
		bundle.put( BREAKING, breaking );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		phase = bundle.getInt( PHASE );
		splitsDone = bundle.getInt( SPLITS );
		splitting = bundle.getBoolean( SPLITTING );
		awake = bundle.getBoolean( AWAKE );
		int[] sk = bundle.contains( SKILL ) ? bundle.getIntArray( SKILL ) : null;
		if (sk != null && sk.length >= 6){
			move = sk[0]; last = sk[1]; rest = sk[2]; combo = sk[3]; aimAt = sk[4]; slant = sk[5] == 1;
		}
		int[] cds = bundle.getIntArray( CDS );
		if (cds != null && cds.length >= 4){
			fieldCD = cds[2]; collapseCD = cds[3];
		}
		collapseCells = bundle.contains( COLLAPSE ) ? bundle.getIntArray( COLLAPSE ) : null;
		breaking = bundle.getBoolean( BREAKING );
		boolean[] w = bundle.getBooleanArray( WARNED );
		if (w != null && w.length >= 3){
			bladeWarned = w[0]; fieldWarned = w[1]; collapseWarned = w[2];
			if (w.length >= 5){ riftWarned = w[3]; quakeWarned = w[4]; }
		}
		if (awake){
			BossHealthBar.assignBoss( this );
			if (HP <= HT / 2) BossHealthBar.bleed( true );
		}
	}
}
