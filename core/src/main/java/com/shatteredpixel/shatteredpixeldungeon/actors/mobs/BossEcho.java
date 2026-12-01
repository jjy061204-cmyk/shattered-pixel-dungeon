/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 30층 요그제바 분체가 분열할 때 균열 발판의 가지 끝에 맺히는 '메아리'
 * 지나온 보스의 모습(보랏빛으로 물든)과 기술 하나를 씀. 모든 기술은 1턴 앞서 표시함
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
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Charm;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Corruption;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Cripple;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Ooze;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.Terror;
import com.shatteredpixel.shatteredpixeldungeon.effects.Beam;
import com.shatteredpixel.shatteredpixeldungeon.effects.CellEmitter;
import com.shatteredpixel.shatteredpixeldungeon.effects.MagicMissile;
import com.shatteredpixel.shatteredpixeldungeon.effects.Speck;
import com.shatteredpixel.shatteredpixeldungeon.effects.Splash;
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
import com.shatteredpixel.shatteredpixeldungeon.utils.GLog;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Bundle;
import com.watabou.utils.Callback;
import com.watabou.utils.PathFinder;
import com.watabou.utils.Random;

import java.util.ArrayList;

public class BossEcho extends Mob {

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
	private int[] marked = null;
	private boolean summoned = false;

	public void setup( Kind kind, int anchor ){
		this.kind = kind;
		this.anchor = anchor;
		this.skillCD = 2;
	}

	public Kind kind(){
		return kind;
	}

	public int anchor(){
		return anchor;
	}

	@Override
	public String name() {
		return Messages.get( this, "name_" + kind.name().toLowerCase() );
	}

	@Override
	public String description() {
		return Messages.get( this, "desc" ) + "\n\n" + Messages.get( this, "skill_" + kind.name().toLowerCase() );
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

	private boolean foe( Char ch ){
		return ch != null && ch != this && ch.isAlive() && ch.alignment != alignment
				&& !(ch instanceof YogFragment) && !(ch instanceof BossEcho);
	}

	private DimensionBossLevel level(){
		return Dungeon.level instanceof DimensionBossLevel ? (DimensionBossLevel) Dungeon.level : null;
	}

	private void hurtHero( Char ch ){
		if (ch != Dungeon.hero) return;
		Statistics.qualifiedForBossChallengeBadge = false;
		if (!ch.isAlive()){
			Dungeon.fail( this );
			GLog.n( Messages.get( this, "kill", name() ) );
		}
	}

	// ── 행동 ──

	@Override
	protected boolean act() {
		if (fieldOfView == null || fieldOfView.length != Dungeon.level.length()){
			fieldOfView = new boolean[Dungeon.level.length()];
		}
		Dungeon.level.updateFieldOfView( this, fieldOfView );

		if (marked != null){
			resolve();
			spend( TICK );
			return true;
		}

		if (skillCD > 0) skillCD--;

		Char h = Dungeon.hero;
		if (skillCD <= 0 && h != null && h.isAlive() && fieldOfView[h.pos] && h.invisible <= 0
				&& Dungeon.level.distance( pos, h.pos ) <= 7 && paralysed <= 0){
			if (aim( h )){
				spend( TICK );
				return true;
			}
		}
		return super.act();
	}

	private void mark( ArrayList<Integer> cells ){
		marked = new int[cells.size()];
		for (int i = 0; i < marked.length; i++){
			marked[i] = cells.get( i );
			GameScene.targetedCell( marked[i], 1f );
		}
		if (sprite != null && sprite.visible){
			sprite.showStatus( CharSprite.WARNING, Messages.get( this, "skill_name_" + kind.name().toLowerCase() ) );
		}
		Sample.INSTANCE.play( Assets.Sounds.CHARGEUP, 0.7f, 1.1f );
		Dungeon.hero.interrupt();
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
				mark( cells );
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
				mark( cells );
				skillCD = 4;
				return true;
			}

			case CAVES:
				for (int i = 0; i < Dungeon.level.length(); i++){
					if (platform( i ) && Dungeon.level.distance( i, h.pos ) <= 1) cells.add( i );
				}
				mark( cells );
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
				mark( cells );
				skillCD = 5;
				return true;
			}
		}
	}

	private void resolve(){
		int[] cells = marked;
		marked = null;
		if (cells == null || cells.length == 0) return;

		switch (kind){
			case GOO:
				for (int c : cells){
					if (Dungeon.level.heroFOV[c]) Splash.at( c, 0x5A2A9A, 4 );
					Char ch = Actor.findChar( c );
					if (!foe( ch )) continue;
					ch.damage( Random.NormalIntRange( 12, 20 ), this );
					if (ch.isAlive()) Buff.affect( ch, Ooze.class ).set( Ooze.DURATION );
					hurtHero( ch );
				}
				Sample.INSTANCE.play( Assets.Sounds.GAS );
				break;

			case TENGU: {
				int c = cells[0];
				if (sprite != null && sprite.parent != null){
					MagicMissile.boltFromChar( sprite.parent, MagicMissile.FORCE, sprite, c, new Callback() {
						@Override
						public void call() {
						}
					} );
				}
				Sample.INSTANCE.play( Assets.Sounds.HIT_SLASH );
				Char ch = Actor.findChar( c );
				if (foe( ch )){
					ch.damage( Random.NormalIntRange( 16, 26 ), this );
					hurtHero( ch );
				}
				break;
			}

			case CAVES:
				for (int c : cells){
					if (Dungeon.level.heroFOV[c]) CellEmitter.get( c ).burst( Speck.factory( Speck.ROCK ), 4 );
					Char ch = Actor.findChar( c );
					if (!foe( ch )) continue;
					ch.damage( Random.NormalIntRange( 14, 22 ), this );
					if (ch.isAlive()) Buff.prolong( ch, Cripple.class, 3f );
					hurtHero( ch );
				}
				Sample.INSTANCE.play( Assets.Sounds.ROCKS );
				PixelScene.shake( 2, 0.5f );
				break;

			case HALLS: default: {
				int last = cells[cells.length - 1];
				if (sprite != null && sprite.parent != null){
					sprite.parent.add( new Beam.DeathRay( sprite.center(), DungeonTilemap.raisedTileCenterToWorld( last ) ) );
				}
				Sample.INSTANCE.play( Assets.Sounds.RAY );
				for (int c : cells){
					Char ch = Actor.findChar( c );
					if (!foe( ch )) continue;
					ch.damage( Random.NormalIntRange( 18, 28 ), this );
					if (ch.sprite != null) ch.sprite.flash();
					hurtHero( ch );
				}
				break;
			}
		}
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
	private static final String MARKED = "marked";
	private static final String SUMMONED = "summoned";

	@Override
	public void storeInBundle( Bundle bundle ) {
		super.storeInBundle( bundle );
		bundle.put( KIND, kind.name() );
		bundle.put( ANCHOR, anchor );
		bundle.put( CD, skillCD );
		if (marked != null) bundle.put( MARKED, marked );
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
		marked = bundle.contains( MARKED ) ? bundle.getIntArray( MARKED ) : null;
		summoned = bundle.getBoolean( SUMMONED );
	}
}
