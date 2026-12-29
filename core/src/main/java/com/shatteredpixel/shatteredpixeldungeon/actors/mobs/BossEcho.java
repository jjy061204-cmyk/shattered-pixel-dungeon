/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 요그제바 분체가 분열할 때 균열 발판의 가지 끝에 맺히는 '메아리'
 * 지나온 보스의 모습(보랏빛으로 물든)과 기술 하나를 씀. 모든 공격은 ChampionStrike로 겨눔 — 한 걸음이면 닿는 빈칸을 반드시 하나 남김
 *   (12-28: 낙석이 영웅 둘레 3x3을 한 턴 만에 덮어 피할 수 없던 것, 구의 산성도 붙어 있으면 못 피하던 것을 고침)
 *
 *  - 구: 산성 뿜기 - 둘레 2칸에 산성 점액 (피해 + 점액)
 *  - 텐구: 순간이동 사격 - 떨어진 발판으로 순간이동한 뒤 영웅 자리를 쏨
 *  - 광산 보스 (고른 광산 루트의 모습): 낙석 - 영웅 둘레 3x3에 바위 (피해 + 절뚝임)
 *  - 드워프 왕: 하수인 소환 (한 번, 망령 둘)
 *  - 지옥 보스 (요그제바): 죽음의 시선 - 영웅을 지나는 줄에 광선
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Buff;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.ScrollOfTeleportation;
import com.shatteredpixel.shatteredpixeldungeon.levels.DimensionBossLevel;
import com.shatteredpixel.shatteredpixeldungeon.levels.Routes;
import com.shatteredpixel.shatteredpixeldungeon.mechanics.Ballistica;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.CharSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.DM300Sprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GnollWarlordSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.GooSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.KingSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.TenguSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.VampireCastleSprites;
import com.shatteredpixel.shatteredpixeldungeon.sprites.YogSprite;
import com.shatteredpixel.shatteredpixeldungeon.tiles.DungeonTilemap;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class BossEcho extends Mob implements ChampionStrike.Struck {

	public enum Kind { GOO, TENGU, CAVES, KING, HALLS }

	private static final int TINT = 0x8A4DFF;

	{
		//그림은 sprite()에서 종류에 따라 만듦 (spriteClass 는 혹시 모를 곳을 위한 기본값)
		spriteClass = YogSprite.class;

		HP = HT = stronger() ? 200 : 150;
		defenseSkill = 26;
		EXP = 10;
		maxLvl = -2;

		properties.add( Property.MINIBOSS );
		properties.add( Property.DEMONIC );

		state = HUNTING;
	}

	private static boolean stronger(){
		return Dungeon.isChallenged( Challenges.STRONGER_BOSSES );
	}

	private Kind kind = Kind.GOO;
	private int anchor = -1;
	private int skillCD = 2;
	private int gaze = -1;              //죽음의 시선이 닿는 끝 칸 (터질 때 광선을 그림)
	private boolean summoned = false;

	public void setup( Kind kind, int anchor ){
		this.kind = kind;
		this.anchor = anchor;
		this.skillCD = 2;
	}

	//맺히자마자 생전의 말을 더듬음
	public void speak(){
		yell( Messages.get( this, "voice_" + voice() ) );
	}

	private String voice(){
		if (kind != Kind.CAVES) return kind.name().toLowerCase( java.util.Locale.ENGLISH );
		switch (Routes.caves()){
			case GNOLL_EMPIRE:   return "caves_gnoll";
			case VAMPIRE_CASTLE: return "caves_vampire";
			default:             return "caves_dm300";
		}
	}

	public Kind kind(){
		return kind;
	}

	public int anchor(){
		return anchor;
	}

	@Override
	public String name() {
		return Messages.get( this, "name_" + voice() );
	}

	@Override
	public String description() {
		return Messages.get( this, "desc" ) + "\n\n" + Messages.get( this, "skill_" + kind.name().toLowerCase( java.util.Locale.ENGLISH ) );
	}

	// ── 모습: 지나온 보스의 그림을 보랏빛으로 ──

	@Override
	public CharSprite sprite() {
		CharSprite s;
		switch (kind){
			case GOO:
				s = new GooSprite(){
					@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
				};
				break;
			case TENGU:
				s = new TenguSprite(){
					@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
				};
				break;
			case CAVES:
				switch (Routes.caves()){
					case GNOLL_EMPIRE:
						s = new GnollWarlordSprite(){
							@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
						};
						break;
					case VAMPIRE_CASTLE:
						s = new VampireCastleSprites.VampireLord(){
							@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
						};
						break;
					default:
						s = new DM300Sprite(){
							@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
						};
						break;
				}
				break;
			case KING:
				s = new KingSprite(){
					@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
				};
				break;
			case HALLS: default:
				s = new YogSprite(){
					@Override public void resetColor(){ super.resetColor(); tint( TINT, 0.5f ); }
				};
				break;
		}
		s.resetColor();
		return s;
	}

	// ── 능력치 ──

	@Override
	public int damageRoll() {
		return stronger() ? Random.NormalIntRange( 16, 26 ) : Random.NormalIntRange( 14, 24 );
	}

	@Override
	public int attackSkill( Char target ) {
		return 40;
	}

	@Override
	public int drRoll() {
		return super.drRoll() + Random.NormalIntRange( 0, 8 );
	}

	private DimensionBossLevel level(){
		return Dungeon.level instanceof DimensionBossLevel ? (DimensionBossLevel) Dungeon.level : null;
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		//겨눈 공격이 터질 때까지 가만히
		if (ChampionStrike.pending( this )){
			spend( TICK );
			return true;
		}

		if (skillCD > 0) skillCD--;

		Char h = Dungeon.hero;
		if (skillCD <= 0 && h != null && h.isAlive() && fieldOfView[h.pos] && h.invisible <= 0
				&& Dungeon.level.distance( pos, h.pos ) <= 7 && paralysed <= 0){
			if (aim( h )){
				spend( Math.max( TICK, ChampionStrike.pending( this ) ? ChampionStrike.delay( this ) : TICK ) );
				return true;
			}
		}
		//막 터뜨린 참에는 바로 때리지 않음 (피한 자리가 곁이어도)
		if (breath){
			breath = false;
			spend( TICK );
			return true;
		}
		return super.act();
	}

	private boolean breath = false;

	private ChampionStrike strike( ChampionStrike.Style style, ArrayList<Integer> cells, int min, int max ){
		ChampionStrike st = ChampionStrike.aim( this, style, cells, min, max, 0 );
		if (sprite != null && sprite.visible){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "skill_name_" + kind.name().toLowerCase( java.util.Locale.ENGLISH ) ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.1f );
		return st;
	}

	private boolean platform( int c ){
		DimensionBossLevel lv = level();
		if (lv != null) return lv.isPlatform( c );
		return c >= 0 && c < Dungeon.level.length() && !Dungeon.level.solid[c] && !Dungeon.level.pit[c];
	}

	private boolean aim( Char h ){
		ArrayList<Integer> cells = new ArrayList<>();
		switch (kind){
			case GOO:
				if (Dungeon.level.distance( pos, h.pos ) > 2) return false;
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (i != pos && platform( i ) && Dungeon.level.distance( i, pos ) <= 2) cells.add( i );
				}
				strike( ChampionStrike.Style.RIFT, cells, 12, 20 ).ooze();
				skillCD = 5;
				return true;

			case TENGU: {
				//떨어진 발판으로 순간이동한 뒤 영웅 자리를 노림
				ArrayList<Integer> spots = new ArrayList<>();
				for (int i = 0; i < Dungeon.level.length(); i++){
					int d = Dungeon.level.distance( i, h.pos );
					if (platform( i ) && d >= 3 && d <= 5 && Actor.findChar( i ) == null) spots.add( i );
				}
				if (!spots.isEmpty()){
					int to = Random.element( spots );
					if (sprite != null && sprite.parent != null) ScrollOfTeleportation.appear( this, to );
					else move( to, false );
				}
				cells.add( h.pos );
				strike( ChampionStrike.Style.STEEL, cells, 18, 28 ).art( ChampionStrike.Art.KNIVES, pos, h.pos );
				skillCD = 4;
				return true;
			}

			case CAVES:
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (platform( i ) && Dungeon.level.distance( i, h.pos ) <= 1) cells.add( i );
				}
				strike( ChampionStrike.Style.QUAKE, cells, 17, 26 ).hex( Cripple.class, 3f );
				skillCD = 5;
				return true;

			case KING:
				if (summoned) return false;
				summoned = true;
				int n = 0;
				for (int nb : PathFinder.NEIGHBOURS8){
					int c = pos + nb;
					if (n >= 2) break;
					if (platform( c ) && Actor.findChar( c ) == null){
						Wraith.spawnAt( c );
						n++;
					}
				}
				if (sprite != null && sprite.visible){
					sprite.showStatus( CharSprite.WARNING, Messages.get( this, "skill_name_king" ) );
					CellEmitter.get( pos ).burst( ShadowParticle.CURSE, 10 );
				}
				Sample.INSTANCE.play( Assets.Sounds.CHALLENGE );
				skillCD = 6;
				return true;

			case HALLS: default: {
				Ballistica b = new Ballistica( pos, h.pos, Ballistica.STOP_SOLID );
				int len = Math.min( b.dist, 9 );
				for (int c : b.subPath( 1, len )){
					if (Dungeon.level.solid[c]) break;
					cells.add( c );
				}
				if (cells.isEmpty()) return false;
				strike( ChampionStrike.Style.RIFT, cells, 18, 28 );
				gaze = cells.get( cells.size() - 1 );
				skillCD = 5;
				return true;
			}
		}
	}

	//겨눈 공격이 터지는 순간
	@Override
	public void onStrike( boolean hit, int from ){
		breath = true;
		if (hit) Statistics.qualifiedForBossChallengeBadge = false;
		if (kind == Kind.HALLS && gaze != -1 && sprite != null && sprite.parent != null){
			sprite.parent.add( new Beam.DeathRay( sprite.center(), DungeonTilemap.raisedTileCenterToWorld( gaze ) ) );
			Sample.INSTANCE.play( Assets.Sounds.RAY );
		}
		if (kind == Kind.CAVES) PixelScene.shake( 2, 0.4f );
		gaze = -1;
	}

	@Override
	public void die( Object cause ) {
		super.die( cause );
		for (Mob m : Dungeon.level.mobs.toArray( new Mob[0] )){
			if (m instanceof YogFragment && m.isAlive()){
				((YogFragment) m).onEchoDefeated( this );
				break;
			}
		}
	}

	@Override
	public boolean reset() {
		return false;
	}

	{
		immunities.add( Charm.class );
		immunities.add( Terror.class );
		immunities.add( Amok.class );
		immunities.add( Corruption.class );
	}

	// ── 저장 ──

	private static final String KIND = "kind";
	private static final String ANCHOR = "anchor";
	private static final String CD = "skill_cd";
	private static final String GAZE = "gaze";
	private static final String SUMMONED = "summoned";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( KIND, kind.name() );
		bundle.put( ANCHOR, anchor );
		bundle.put( CD, skillCD );
		bundle.put( GAZE, gaze );
		bundle.put( SUMMONED, summoned );
	}

	@Override
	public void restoreFromBundle( Bundle bundle ) {
		super.restoreFromBundle( bundle );
		try {
			kind = Kind.valueOf( bundle.getString( KIND ) );
		} catch (Exception e){
			kind = Kind.GOO;
		}
		anchor = bundle.getInt( ANCHOR );
		skillCD = bundle.getInt( CD );
		gaze = bundle.contains( GAZE ) ? bundle.getInt( GAZE ) : -1;
		summoned = bundle.getBoolean( SUMMONED );
	}
}
