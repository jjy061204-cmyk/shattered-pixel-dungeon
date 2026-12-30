/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 왕도 사람들의 예고 공격: 바닥에 빛깔 있는 표시가 뜨고, 영웅이 한 번 움직일 틈을 준 뒤 터짐. 영웅이 선 칸이 겨눠지면 한 걸음에 닿는 빈칸을 반드시 하나 남김 (같은 때에 터지는 다른 예고까지 함께 봄)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.actors.buffs;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Actor;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Archmage;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.Mob;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.Champion;
import com.shatteredpixel.shatteredpixeldungeon.effects.AuroraSlash;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.BloodSwordFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.EtherBolt;
import com.shatteredpixel.shatteredpixeldungeon.effects.FloatingText;
import com.shatteredpixel.shatteredpixeldungeon.effects.FxSheet;
import com.shatteredpixel.shatteredpixeldungeon.effects.MageFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.PhantomRun;
import com.shatteredpixel.shatteredpixeldungeon.effects.Pushing;
import com.shatteredpixel.shatteredpixeldungeon.effects.SheetFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.TargetedCell;
import com.shatteredpixel.shatteredpixeldungeon.effects.VampireFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BlastParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.BloodParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.FlameParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.GoldSparkle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.LeafParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SmokeParticle;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.SparkParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.wands.WandOfBlastWave;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.ThrowingKnife;
import com.shatteredpixel.shatteredpixeldungeon.items.weapon.missiles.darts.Dart;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.YogFragmentSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.MissileSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.GameMath;
import com.watabou.utils.PathFinder;
import com.watabou.utils.PointF;
import com.watabou.utils.Random;

import java.util.ArrayList;
import java.util.Collection;
import java.util.HashSet;

public class ChampionStrike extends FlavourBuff {

	//바닥에 터지는 모습과 덧붙는 효과
	public enum Style {
		STEEL( 0xFF4028 ), ROYAL( 0xFFD040 ), SHADOW( 0xA070E0 ), ARROW( 0x90F070 ), VINE( 0x40C060 ), BOMB( 0xFF8030 ),
		FIRE( 0xFF7A20 ), ICE( 0x7CD0FF ), STORM( 0xFFF060 ), ARCANE( 0x50D0F0 ), LIGHT( 0xFFF0A0 ), DEATH( 0xB050FF ), STAR( 0xA0B0FF ),
		//어두운 그림자가 쓰는 것
		BLOOD( 0xE82048 ), WIND( 0x70E0B0 ), EARTH( 0xD09850 ), WATER( 0x4090FF ), ETHER( 0x90C8FF ), GOLD( 0xFFC830 ), VIOLET( 0xA878FF ),
		//요그제바의 분체: 시공의 빛(포격)·내리꽂기
		RIFT( 0xB464FF ), QUAKE( 0xFFA030 ),
		//잠식된 도서관장: 움직이는 서가
		SHELF( 0xFFB850 ), RUNE( 0x58A8FF );

		public final int color;
		Style( int color ){ this.color = color; }
		public boolean magic(){ return ordinal() >= FIRE.ordinal() && this != QUAKE && this != SHELF; }
	}

	//한 번만 그리는 큰 그림
	public enum Art { NONE, ROYAL_ARC, ROYAL_DASH, BASH, METEOR, SHADOW_DASH, KNIVES, ARROW, SLASH, CROSS, SPIN, BREATH, LANCE, LAND, PENTA,
		//영웅이 쓰는 이펙트 그대로 (어두운 그림자)
		BLOOD_LANCE, BLOOD_STAKE, BLOOD_DOWN, BLOOD_UP, BLOOD_THRUST, BLOOD_SLAM, AURORA, ETHER_BOLT,
		//부채꼴로 날아가는 화살들
		ARROWS }

	{
		revivePersists = false;
		//영웅이 움직인 다음, 몬스터들보다 먼저 터짐
		actPriority = MOB_PRIO + 1;
	}

	private Style style = Style.STEEL;
	private Art art = Art.NONE;
	private int[] cells = new int[0];
	private int min, max, depth, branch;
	private int origin = -1, center = -1;   //그림과 밀려나는 방향의 기준
	private int push = 0;                   //밀려나는 칸
	private boolean pull = false;           //밀어내는 대신 끌어당김
	private int[] path = null;              //주인이 지나갈 길 (마지막 칸에 섬)
	private boolean hop = false, halt = false;   //뛰어내림 / 맞은 이 앞에서 멈춤
	private int bleed = 0;
	private float burn = 4;                 //불·폭탄에 맞은 이가 불타는 턴
	private float drain = 0;                //입힌 피해에서 주인이 회복하는 몫
	private Class<? extends FlavourBuff> hex = null;
	private float hexTurns = 0;
	private FxSheet fx = null;              //한 번 그리는 그림 (Art 대신 직접 고름)
	private Way way = Way.MIDDLE;
	private boolean ooze = false;
	private boolean sparse = false;         //여러 줄이 한꺼번에 터질 때: 칸마다 터지는 그림을 셋에 하나만
	private boolean herd = false;           //주인의 동료들이 길을 따라 달려 지나감 (PhantomHost)

	//그림을 놓는 법: 몸 높이 / 바닥 / 바닥에 깖 / 겨눈 쪽으로 돌림 / 휘두름 / 길을 따라 이음
	public enum Way { MIDDLE, FLOOR, LAY, TURN, ARC, STREAK, FLY }

	//영웅이 한 번 움직일 수 있을 때까지의 시간
	public static float fairDelay(){
		return GameMath.gate( TICK, (int) Math.ceil( Dungeon.hero.cooldown() ), 3 * TICK );
	}

	//겨눈 뒤 터질 때까지. 살려 보낸 보스가 도우러 왔을 때(아군)는 영웅을 기다릴 필요가 없음
	public static float delay( Char host ){ return ours( host ) ? TICK : fairDelay(); }

	private static boolean ours( Char host ){ return host.alignment == Char.Alignment.ALLY; }

	public static final float ALLY_DAMAGE = 0.35f;   //다친 몸으로 거드는 것이라 약함

	public static ChampionStrike aim( Char host, Style style, Collection<Integer> area, int min, int max, float extra ){
		return aim( host, style, area, min, max, extra, false );
	}

	//wide: 넓지만 두 걸음 움직일 틈을 주는 공격 — 빈칸을 뚫어 두지 않음 (모양이 또렷하게)
	public static ChampionStrike aim( Char host, Style style, Collection<Integer> area, int min, int max, float extra, boolean wide ){
		boolean ours = ours( host );
		float delay = delay( host ) + extra;
		HashSet<Integer> cells = new HashSet<>();
		for (int c : area) if (c >= 0 && c < Dungeon.level.length() && Dungeon.level.insideMap( c ) && !Dungeon.level.solid[c]) cells.add( c );
		int escape = -1;
		if (!ours && (!wide || Dungeon.hero.rooted || Dungeon.hero.paralysed > 0)) escape = leaveEscape( cells, delay );
		ChampionStrike s = Buff.append( host, ChampionStrike.class, delay );
		s.escape = escape;
		s.style = style;
		float k = ours ? ALLY_DAMAGE : host instanceof Champion && Champion.strong() ? 1.15f : 1f;
		s.min = Math.round( min * k );
		s.max = Math.round( max * k );
		s.origin = s.center = host.pos;
		s.depth = Dungeon.depth;
		s.branch = Dungeon.branch;
		s.cells = new int[cells.size()];
		int i = 0;
		for (int c : cells){
			s.cells[i++] = c;
			if (ours) continue;   //바닥의 표시는 영웅이 피해야 할 것만
			TargetedCell tc = GameScene.targetedCell( c, style.color, delay );
			if (tc != null && (style.color & 0xFF) >= 0xC0) tc.tint();   //푸른 기운이 있는 빛깔 (나머지는 원작처럼 곱하기만)
			if (tc != null && extra >= 1) tc.distant();   //두 턴 뒤에 터지는 것은 옅게 떠 있다가 마지막 턴에 짙어짐
		}
		if (!ours) Dungeon.hero.interrupt();
		return s;
	}

	public ChampionStrike art( Art a, int origin, int center ){ art = a; this.origin = origin; this.center = center; return this; }
	public ChampionStrike push( int origin, int power ){ this.origin = origin; push = power; return this; }
	//주인 쪽으로 끌어당김 (곁까지만)
	public ChampionStrike pull( int power ){ push = power; pull = true; return this; }
	public ChampionStrike bleed( int n ){ bleed = n; return this; }
	//맞은 이가 산성 점액을 뒤집어씀 (구의 메아리)
	public ChampionStrike ooze(){ ooze = true; return this; }
	public ChampionStrike sparse(){ sparse = true; return this; }
	public ChampionStrike burn( float turns ){ burn = turns; return this; }
	public ChampionStrike drain( float k ){ drain = k; return this; }
	//주인의 동료 그림이 from에서 to로 달려 지나감
	public ChampionStrike herd( int from, int to ){ herd = true; origin = from; center = to; return this; }
	//맞은 이에게 덧붙는 해로운 효과
	public ChampionStrike hex( Class<? extends FlavourBuff> buff, float turns ){ hex = buff; hexTurns = turns; return this; }
	public ChampionStrike fx( FxSheet sheet, Way way, int origin, int center ){
		fx = sheet;
		this.way = way;
		this.origin = origin;
		this.center = center;
		return this;
	}

	//주인이 길을 따라 미끄러져 감. halt: 맞은 이가 있으면 그 앞에서 멈춤
	public ChampionStrike dash( Collection<Integer> path, boolean halt ){
		this.path = new int[path.size()];
		int i = 0;
		for (int c : path) this.path[i++] = c;
		this.halt = halt;
		return this;
	}

	//주인이 그 칸(또는 옆)으로 뛰어내림
	public ChampionStrike leap( int cell ){
		path = new int[]{ cell };
		hop = true;
		return this;
	}

	private volatile boolean armed = true;
	//아직 터지지 않았는지 (겨누는 동안만 보이는 그림이 물어봄)
	public boolean armed(){ return armed; }

	@Override
	public void detach(){
		armed = false;
		super.detach();
	}

	public static boolean pending( Char host ){ return host.buff( ChampionStrike.class ) != null; }

	//적 누군가가 이 칸을 겨누고 있는지
	public static boolean threatened( int cell ){
		for (Char ch : Actor.chars()) if (!ours( ch )) for (ChampionStrike s : ch.buffs( ChampionStrike.class )) for (int c : s.cells) if (c == cell) return true;
		return false;
	}

	//비워 둔 칸 (없으면 -1). 벽을 등지고 있을 때 겨눈 뒤에 다른 기사가 그 칸으로 걸어 들어가면 피할 데가 없어져서, 터질 때까지 적이 들어서지 않게 함
	private int escape = -1;
	public static boolean keeps( Mob who, int cell ){
		if (who.alignment == Char.Alignment.ALLY || Dungeon.hero == null || Dungeon.level.distance( cell, Dungeon.hero.pos ) > 1) return false;
		for (Char ch : Actor.chars()){
			for (ChampionStrike s : ch.buffs( ChampionStrike.class )) if (s.escape == cell && s.armed) return true;
			for (InvertedStrike s : ch.buffs( InvertedStrike.class )) if (s.keeps( cell )) return true;
		}
		return false;
	}

	//영웅이 선 칸이 겨눠졌다면, 한 걸음에 닿는 칸 중 하나는 반드시 비움. 돌려줌: 그 칸
	private static int leaveEscape( HashSet<Integer> cells, float delay ){
		int h = Dungeon.hero.pos;
		if (Dungeon.hero.rooted || Dungeon.hero.paralysed > 0) cells.remove( h );
		HashSet<Integer> others = new HashSet<>();
		for (Char ch : Actor.chars()) if (!ours( ch )) for (ChampionStrike s : ch.buffs( ChampionStrike.class )){
			if (Math.abs( s.cooldown() - delay ) < 1f) for (int c : s.cells) others.add( c );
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
		int c = open.isEmpty() ? h : Random.element( open );
		cells.remove( c );
		return c;
	}

	private boolean foe( Char ch ){
		return ch != null && ch != target && ch.isAlive() && ch.alignment != target.alignment && ch.alignment != Char.Alignment.NEUTRAL;
	}

	@Override
	public boolean act(){
		Char host = target;
		detach();
		if (depth != Dungeon.depth || branch != Dungeon.branch || host == null || !host.isAlive()) return true;
		//주인이 기절하면 몸으로 하는 공격은 끊김
		if (host.paralysed > 0 && !style.magic()) return true;
		target = host;

		show();

		HashSet<Integer> struck = new HashSet<>();
		for (int c : cells) struck.add( c );
		boolean met = false;
		int drained = 0;
		int stop = -1;
		if (path != null && halt){
			for (int i = 0; i < path.length; i++) if (foe( Actor.findChar( path[i] ) )){ stop = i; break; }
		}
		int before = host.pos;
		for (int c : cells){
			Char ch = Actor.findChar( c );
			if (!foe( ch )) continue;
			met = true;
			int dmg = Random.NormalIntRange( min, max ) - (style.magic() ? 0 : ch.drRoll());
			if (dmg > 0) ch.damage( dmg, style == Style.FIRE ? new Archmage.RawFire() : style.magic() ? new Archmage.RawMagic() : host );
			if (dmg > 0) drained += Math.round( dmg * drain );
			if (ch.sprite != null && ch.sprite.visible){
				if (style == Style.STEEL || style == Style.ROYAL || style == Style.SHADOW) new SheetFX( FxSheet.T_HIT ).at( ch.sprite.center() ).show();
				ch.sprite.flash();
			}
			if (ch.isAlive()){
				if (style == Style.FIRE || style == Style.BOMB) Buff.affect( ch, Burning.class ).reignite( ch, burn );
				if (style == Style.ICE) Buff.prolong( ch, Chill.class, 4f );
				if (style == Style.STORM) Buff.prolong( ch, Vulnerable.class, 4f );
				if (style == Style.LIGHT && !ours( host )) Buff.prolong( ch, Blindness.class, 2f );
				if (style == Style.VINE) Buff.prolong( ch, Roots.class, ours( host ) ? 2f : 3f );
				if (style == Style.DEATH) Buff.prolong( ch, Weakness.class, 8f );
				if (style == Style.EARTH) Buff.prolong( ch, Cripple.class, 3f );
				if (hex != null) Buff.prolong( ch, hex, hexTurns );
				if (ooze) Buff.affect( ch, Ooze.class ).set( Ooze.DURATION );
				if (bleed > 0 && dmg > 0) Buff.affect( ch, Bleeding.class ).set( bleed );
				if (push > 0 && !ours( host )){   //아군이 밀쳐 내면 영웅이 붙어 때리기 어려움
					int d = pull ? away( ch.pos, host.pos ) : away( origin, ch.pos );
					int far = pull ? Math.min( push, Dungeon.level.distance( ch.pos, host.pos ) - 1 ) : push;
					if (d != 0 && far > 0) WandOfBlastWave.throwChar( ch, new Ballistica( ch.pos, ch.pos + d, Ballistica.MAGIC_BOLT ), far, false, false, host );
				}
			}
			if (ch == Dungeon.hero && !ch.isAlive()){
				Dungeon.fail( host );
				GLog.n( Messages.capitalize( Messages.get( Char.class, "kill", host.name() ) ) );
			}
		}
		if (path != null && !host.rooted) go( host, stop );
		if (drained > 0 && host.HP < host.HT){
			drained = Math.min( drained, host.HT - host.HP );
			host.HP += drained;
			if (host.sprite != null) host.sprite.showStatusWithIcon( CharSprite.POSITIVE, Integer.toString( drained ), FloatingText.HEALING );
		}
		if (host instanceof Struck) ((Struck) host).onStrike( met, before );
		return true;
	}

	//겨눈 공격이 터진 뒤 주인에게 알림
	public interface Struck { void onStrike( boolean hit, int from ); }

	//길을 따라 나아가는 그림을 스스로 그리는 이 (요그제바의 분체)
	public interface Lunging { void lunge( int from, int to, boolean hop ); }

	//길을 따라 달려 지나가는 동료 그림을 내어 주는 이
	public interface PhantomHost { PhantomRun phantom(); }

	private void go( Char host, int stop ){
		int to = -1;
		if (hop){
			if (free( path[0] ) || path[0] == host.pos) to = path[0];
			else {
				ArrayList<Integer> near = new ArrayList<>();
				for (int n : PathFinder.NEIGHBOURS8) if (free( path[0] + n ) || path[0] + n == host.pos) near.add( path[0] + n );
				if (!near.isEmpty()) to = Random.element( near );
			}
		} else {
			for (int i = (stop >= 0 ? stop : path.length) - 1; i >= 0; i--) if (free( path[i] )){ to = path[i]; break; }
		}
		if (to == -1 || to == host.pos) return;
		int old = host.pos;
		host.pos = to;
		if (host.sprite instanceof Lunging) ((Lunging) host.sprite).lunge( old, to, hop );
		else if (host.sprite != null){
			if (hop && host.sprite.parent != null && (Dungeon.level.heroFOV[old] || Dungeon.level.heroFOV[to])) host.sprite.jump( old, to, 20, 0.25f, null );
			else Actor.add( new Pushing( host, old, to ) );
		}
		Dungeon.level.occupyCell( host );
	}

	private static boolean free( int c ){
		return Dungeon.level.insideMap( c ) && Dungeon.level.passable[c] && !Dungeon.level.solid[c] && Actor.findChar( c ) == null;
	}

	//from에서 멀어지는 이웃 칸 방향
	public static int away( int from, int at ){
		int w = Dungeon.level.width(), dx = at % w - from % w, dy = at / w - from / w;
		if (dx == 0 && dy == 0) return 0;
		double a = Math.atan2( dy, dx );
		return (int) Math.round( Math.cos( a ) ) + (int) Math.round( Math.sin( a ) ) * w;
	}

	// ───── 보이는 것 ─────

	private void show(){
		boolean seen = false;
		int n = 0;
		for (int c : cells){
			if (!Dungeon.level.heroFOV[c]) continue;
			seen = true;
			if (ours( target ) && !nearFoe( c )) continue;   //거드는 이의 이펙트는 적 둘레에만 (피해야 할 표시를 가리지 않게)
			if (sparse && n % 3 != 0){
				n++;
				continue;
			}
			boolean few = cells.length <= 9 || n % 3 == 0;   //넓은 공격은 셋에 하나만 큰 그림 (난잡하지 않게)
			n++;
			switch (style){
				case STEEL: case ROYAL: CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 1 ); break;
				case SHADOW: CellEmitter.get( c ).burst( SmokeParticle.FACTORY, 3 ); break;
				case ARROW:
					CellEmitter.get( c ).burst( LeafParticle.GENERAL, 2 );
					if (art == Art.NONE) drop( c );
					break;
				case VINE: MageFX.play( FxSheet.E_GRASP, MageFX.floor( c ) ); CellEmitter.get( c ).burst( LeafParticle.GENERAL, 2 ); break;
				case BOMB:
					CellEmitter.get( c ).burst( BlastParticle.FACTORY, 4 );
					CellEmitter.get( c ).burst( SmokeParticle.FACTORY, 2 );
					break;
				case FIRE: CellEmitter.get( c ).burst( FlameParticle.FACTORY, 4 ); break;
				case ICE: if (cells.length <= 25 || n % 2 == 0) MageFX.play( n % 3 == 0 ? FxSheet.I_SPIKE_A : n % 3 == 1 ? FxSheet.I_SPIKE_B : FxSheet.I_SPIKE_C, MageFX.floor( c ) ); break;
				case STORM:
					if (few) MageFX.play( FxSheet.S_STRIKE, MageFX.floor( c ) );
					CellEmitter.get( c ).burst( SparkParticle.FACTORY, 3 );
					break;
				case ARCANE: if (few) MageFX.play( FxSheet.A_HIT, c ); CellEmitter.get( c ).burst( MageFX.Mote.RISE, 2 ); break;
				case LIGHT:
					if (few){
						PointF p = MageFX.floor( c );
						GameScene.effect( new Beam.SunRay( new PointF( p.x, p.y - 60 ), p ) );
					}
					CellEmitter.get( c ).burst( Speck.factory( Speck.LIGHT ), 2 );
					break;
				case DEATH:
					//손은 몇 개만 솟음 (난잡하지 않게)
					if (n % (cells.length > 12 ? 5 : 3) == 1) MageFX.play( FxSheet.D_HAND, MageFX.floor( c ) );
					else CellEmitter.get( c ).burst( ShadowParticle.UP, 2 );
					break;
				case VIOLET: CellEmitter.get( c ).burst( ShadowParticle.CURSE, 3 ); break;
				case STAR: if (few) MageFX.play( FxSheet.C_HIT, c ); else MageFX.play( FxSheet.C_GLINT, c ); break;
				case BLOOD: CellEmitter.get( c ).burst( BloodParticle.BURST, 4 ); break;
				case WIND:
					if (few && fx == null) MageFX.play( FxSheet.W_HIT, c );
					CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 1 );
					break;
				case EARTH:
					if (few && fx == null && !herd && n % 2 == 1) MageFX.play( n % 4 == 1 ? FxSheet.E_SPIKE_A : FxSheet.E_SPIKE_B, MageFX.floor( c ) );
					CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 1 );
					break;
				case WATER: if (few && fx == null) MageFX.play( FxSheet.Q_HIT, MageFX.floor( c ) ); break;
				case ETHER:
					if (few && fx == null && n % 2 == 1) MageFX.play( FxSheet.A_HIT, c );
					else CellEmitter.get( c ).burst( MageFX.Mote.RISE, 1 );
					break;
				case GOLD: CellEmitter.get( c ).burst( GoldSparkle.BURST, 3 ); break;
				case RIFT: CellEmitter.get( c ).burst( YogFragmentSprite.Mote.RIFT, few ? 4 : 2 ); break;
				case RUNE:  CellEmitter.get( c ).burst( MageFX.Mote.RISE, sparse ? 1 : 2 ); break;   //큰 그림은 도서관장이 자리마다 하나씩
				case SHELF: CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 1 ); break;
				case QUAKE:
					CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 1 );
					CellEmitter.get( c ).burst( Speck.factory( Speck.DUST ), 1 );
					break;
			}
		}
		if (target.sprite != null && (seen || Dungeon.level.heroFOV[target.pos])) paint();
		if (!seen) return;
		switch (style){
			case STEEL:  Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, Random.Float( 0.8f, 0.95f ) ); break;
			case ROYAL:  Sample.INSTANCE.play( Assets.Sounds.HIT_STRONG, 1f, Random.Float( 0.9f, 1.05f ) ); PixelScene.shake( 1, 0.2f ); break;
			case SHADOW: Sample.INSTANCE.play( Assets.Sounds.HIT_STAB, 1f, 1.1f ); break;
			case ARROW:  Sample.INSTANCE.play( Assets.Sounds.HIT_ARROW, 1f, Random.Float( 0.9f, 1.1f ) ); break;
			case VINE:   Sample.INSTANCE.play( Assets.Sounds.PLANT, 1f, 0.8f ); break;
			case BOMB:   Sample.INSTANCE.play( Assets.Sounds.BLAST, 0.8f ); PixelScene.shake( 2, 0.3f ); break;
			case FIRE:   Sample.INSTANCE.play( Assets.Sounds.BURNING ); break;
			case ICE:    Sample.INSTANCE.play( Assets.Sounds.SHATTER, 0.8f, 1f ); break;
			case STORM:  Sample.INSTANCE.play( Assets.Sounds.LIGHTNING ); break;
			case ARCANE: Sample.INSTANCE.play( Assets.Sounds.ZAP, 1f, 0.8f ); break;
			case LIGHT:  Sample.INSTANCE.play( Assets.Sounds.RAY, 1f, 1.2f ); break;
			case DEATH:  Sample.INSTANCE.play( Assets.Sounds.CURSED, 1f, 0.8f ); break;
			case STAR:   Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 1.1f ); break;
			case BLOOD:  Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH, 1f, 0.7f ); break;
			case WIND:   Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.6f ); break;
			case EARTH:  Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 1.1f ); PixelScene.shake( 1, 0.3f ); break;
			case WATER:  Sample.INSTANCE.play( Assets.Sounds.WATER, 1f, 0.8f ); break;
			case ETHER:  Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 0.8f ); break;
			case GOLD:   Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 0.9f ); break;
			case VIOLET: Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 1f, 0.7f ); break;
			case RIFT:   Sample.INSTANCE.play( Assets.Sounds.ZAP, 1f, 0.7f ); Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.8f, 0.8f ); break;
			case RUNE:   Sample.INSTANCE.play( Assets.Sounds.HIT_MAGIC, 0.9f, 0.9f ); break;
			case SHELF:  Sample.INSTANCE.play( Assets.Sounds.MISS, 1f, 0.5f ); break;
			case QUAKE:  Sample.INSTANCE.play( Assets.Sounds.ROCKS, 1f, 0.8f ); PixelScene.shake( 3, 0.4f ); break;
		}
	}

	private static boolean nearFoe( int c ){
		for (Char ch : Actor.chars()) if (ch.alignment == Char.Alignment.ENEMY && ch.isAlive() && Dungeon.level.distance( c, ch.pos ) <= 1) return true;
		return false;
	}

	private static void drop( int c ){
		PointF p = MageFX.floor( c );
		MissileSprite m = (MissileSprite) Dungeon.hero.sprite.parent.recycle( MissileSprite.class );
		m.reset( new PointF( p.x - 14 + Random.Float( -3, 3 ), p.y - 60 ), new PointF( p.x + Random.Float( -3, 3 ), p.y ), new Dart(), null );
	}

	private void paint(){
		PointF a = MageFX.middle( origin ), b = MageFX.middle( center );
		float dir = SheetFX.angle( a, b );
		boolean left = center % Dungeon.level.width() < origin % Dungeon.level.width();
		if (fx != null) switch (way){
			case MIDDLE: MageFX.play( fx, b ); break;
			case FLOOR:  MageFX.play( fx, MageFX.floor( center ) ); break;
			case LAY:    new SheetFX( fx ).at( MageFX.floor( center ) ).lay(); break;
			case TURN:   new SheetFX( fx ).at( a ).turn( dir ).show(); break;
			case ARC:    new SheetFX( fx ).at( a ).turn( dir, left ).show(); break;
			case STREAK: MageFX.streak( fx, a, b, Math.max( 14, fx.w * 0.45f ), 0, 0.02f ); break;
			case FLY:    MageFX.fly( fx, a, b, 300f, style.color, null ); break;
		}
		if (herd && target instanceof PhantomHost){
			PhantomRun run = ((PhantomHost) target).phantom();
			if (run != null){
				PointF from = DungeonTilemap.tileCenterToWorld( origin ), to = DungeonTilemap.tileCenterToWorld( center );
				from.y += DungeonTilemap.SIZE * 0.35f;
				to.y += DungeonTilemap.SIZE * 0.35f;
				run.path( from, to, 0.16f + PointF.distance( from, to ) / 320f, 0 ).show();
			} else MageFX.streak( FxSheet.E_LINES, a, b, 24, 0, 0.02f );
		}
		switch (art){
			case ROYAL_ARC:   new SheetFX( FxSheet.R_ARCB ).at( a ).turn( dir, left ).show(); break;
			case ROYAL_DASH:  MageFX.streak( FxSheet.R_CUT, a, b, 26, 0, 0.02f ); break;
			case BASH:        new SheetFX( FxSheet.N_BASH ).at( b ).turn( dir ).show(); break;
			case METEOR:      MageFX.play( FxSheet.F_METEOR_HIT, MageFX.floor( center ) ); PixelScene.shake( 2, 0.3f ); break;
			case SHADOW_DASH: MageFX.streak( FxSheet.E_LINE, a, b, 60, 0, 0.02f ); break;
			case SLASH:       new SheetFX( FxSheet.N_ARCB ).at( a ).turn( dir, left ).show(); break;
			case CROSS:       new SheetFX( FxSheet.R_CUT ).at( b ).turn( 45 ).show(); new SheetFX( FxSheet.R_CUT ).at( b ).turn( 135 ).delay( 0.06f ).show(); break;
			case SPIN:        MageFX.play( FxSheet.T_SPIN, a ); break;
			case BREATH:      new SheetFX( FxSheet.F_BREATH ).at( a ).turn( dir ).show(); break;
			case LANCE:       MageFX.streak( FxSheet.N_CUT, a, b, 24, 0, 0.02f ); break;
			case LAND:        MageFX.play( FxSheet.E_SPIKE_A, MageFX.floor( center ) ); CellEmitter.get( center ).burst( Speck.factory( Speck.ROCK ), 5 ); PixelScene.shake( 2, 0.3f ); break;
			case BLOOD_LANCE:  VampireFX.shoot( VampireFX.Projectile.LANCE, a, b, 0, null ); break;
			case BLOOD_STAKE:  VampireFX.shoot( VampireFX.Projectile.STAKE, a, b, 0, null ); break;
			case BLOOD_DOWN:   BloodSwordFX.slash( target.sprite, center, 0 ); break;
			case BLOOD_UP:     BloodSwordFX.slash( target.sprite, center, 1 ); break;
			case BLOOD_THRUST: BloodSwordFX.slash( target.sprite, center, 2 ); break;
			case BLOOD_SLAM:   VampireFX.atBig( center, VampireFX.B_IMPACT, 0.62f, 0.6f ); PixelScene.shake( 1, 0.2f ); break;
			case AURORA:       AuroraSlash.play( target.sprite, center, 6, 70 ); break;
			case ETHER_BOLT:   EtherBolt.shoot( target.sprite, center, null ); break;
			case PENTA:       new SheetFX( FxSheet.C_PENTA ).at( MageFX.floor( center ) ).lay(); break;
			case ARROW:
				MageFX.streak( FxSheet.W_CUT, a, b, 44, 0, 0.02f );
				((MissileSprite) target.sprite.parent.recycle( MissileSprite.class )).reset( a, b, new Dart(), null );
				break;
			case ARROWS: {
				int gap = Math.max( 4, cells.length / 7 );
				for (int i = 0; i < cells.length; i += gap) ((MissileSprite) target.sprite.parent.recycle( MissileSprite.class )).reset( a, MageFX.middle( cells[i] ), new Dart(), null );
				break;
			}
			case KNIVES:
				for (int i = 0; i < cells.length; i++) if (i % 3 == 0) ((MissileSprite) target.sprite.parent.recycle( MissileSprite.class )).reset( a, MageFX.middle( cells[i] ), new ThrowingKnife(), null );
				break;
			default: break;
		}
	}

	// ───── 저장 ─────

	@Override
	public void storeInBundle( Bundle b ){
		super.storeInBundle( b );
		b.put( "style", style );
		b.put( "art", art );
		b.put( "cells", cells );
		b.put( "escape", escape );
		b.put( "min", min );
		b.put( "max", max );
		b.put( "depth", depth );
		b.put( "branch", branch );
		b.put( "origin", origin );
		b.put( "center", center );
		b.put( "push", push );
		b.put( "pull", pull );
		b.put( "hop", hop );
		b.put( "halt", halt );
		b.put( "bleed", bleed );
		b.put( "drain", drain );
		b.put( "burn", burn );
		b.put( "sparse", sparse );
		b.put( "herd", herd );
		if (hex != null) b.put( "hex", hex );
		b.put( "hex_turns", hexTurns );
		b.put( "ooze", ooze );
		b.put( "way", way );
		if (fx != null) b.put( "fx", fx );
		if (path != null) b.put( "path", path );
	}

	@Override
	public void restoreFromBundle( Bundle b ){
		super.restoreFromBundle( b );
		style = b.getEnum( "style", Style.class );
		art = b.getEnum( "art", Art.class );
		cells = b.getIntArray( "cells" );
		escape = b.contains( "escape" ) ? b.getInt( "escape" ) : -1;
		min = b.getInt( "min" );
		max = b.getInt( "max" );
		depth = b.getInt( "depth" );
		branch = b.getInt( "branch" );
		origin = b.getInt( "origin" );
		center = b.getInt( "center" );
		push = b.getInt( "push" );
		pull = b.getBoolean( "pull" );
		hop = b.getBoolean( "hop" );
		halt = b.getBoolean( "halt" );
		bleed = b.getInt( "bleed" );
		drain = b.getFloat( "drain" );
		sparse = b.getBoolean( "sparse" );
		if (b.contains( "burn" )) burn = b.getFloat( "burn" );
		herd = b.getBoolean( "herd" );
		if (b.contains( "hex" )) hex = b.getClass( "hex" );
		hexTurns = b.getFloat( "hex_turns" );
		ooze = b.getBoolean( "ooze" );
		if (b.contains( "way" )) way = b.getEnum( "way", Way.class );
		if (b.contains( "fx" )) fx = b.getEnum( "fx", FxSheet.class );
		if (b.contains( "path" )) path = b.getIntArray( "path" );
	}
}
