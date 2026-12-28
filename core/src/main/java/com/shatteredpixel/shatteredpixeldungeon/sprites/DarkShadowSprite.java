/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 어두운 그림자의 그림: 지금 영웅의 그림(직업·어나더·갑옷 단계)을 그대로 쓰되, 파멸에 걸린 것처럼 언제나 검게
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.sprites;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.Char;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.ChampionStrike;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.HeroClass;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.citadel.DarkShadow;
import com.shatteredpixel.shatteredpixeldungeon.effects.HeroAttackFX;
import com.shatteredpixel.shatteredpixeldungeon.effects.particles.ShadowParticle;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.watabou.noosa.Game;
import com.watabou.noosa.MovieClip;
import com.watabou.noosa.TextureFilm;
import com.watabou.utils.Callback;
import com.watabou.utils.PointF;

public class DarkShadowSprite extends MobSprite {

	//파멸(DarkBlock, 0.4)처럼 검게. 밝은 옷을 입은 영웅도 그림자로 보이도록 조금 더 어두움
	private static final float DARK = 0.3f;

	private final HeroClass look;

	public DarkShadowSprite(){
		super();
		look = Dungeon.hero != null ? Dungeon.hero.heroClass : HeroClass.WARRIOR;
		texture( look.hdSheet() != null ? look.hdSheet() : look.spritesheet() );
		wear( Dungeon.hero != null ? Dungeon.hero.tier() : 0 );
	}

	private void wear( int tier ){
		int[][] hd = look.hdSheet() != null ? HeroSprite.hdAnims( look ) : null;
		if (hd != null){
			TextureFilm film = new TextureFilm( texture, HeroSprite.HD_WIDTH, HeroSprite.HD_HEIGHT );
			float s = HeroSprite.HD_SCALE * look.hdScale();
			HeroSprite.smooth( texture, s );
			scale.set( s );
			idle = HeroSprite.hdAnim( film, hd[0], true );
			run = HeroSprite.hdAnim( film, hd[1], true );
			die = HeroSprite.hdAnim( film, hd[2], false );
			attack = HeroSprite.hdAnim( film, hd[3], false );
		} else {
			TextureFilm film = new TextureFilm( HeroSprite.tiers(), tier, 12, 15 );
			idle = new Animation( 1, true );
			idle.frames( film, 0, 0, 0, 1, 0, 0, 1, 1 );
			run = new Animation( 20, true );
			run.frames( film, 2, 3, 4, 5, 6, 7 );
			die = new Animation( 12, false );
			die.frames( film, 8, 9, 10, 11, 12, 11 );
			attack = new Animation( 15, false );
			attack.frames( film, 13, 14, 15, 0 );
		}
		zap = attack.clone();
		play( idle, true );
		resetColor();
	}

	@Override
	public void link( Char ch ) {
		super.link( ch );
		if (ch instanceof DarkShadow) wear( ((DarkShadow) ch).tier );
	}

	@Override
	public void resetColor() {
		super.resetColor();
		brightness( DARK );
	}

	//뱀파이어·정령사·마법 기사·도박사는 영웅일 때와 같은 고유 참격 (영웅과 같은 그림, 검게)
	//(synchronized를 붙이면 멈출 수 있음 — HeroSprite.attack)
	@Override
	public void attack( int cell, Callback callback ) {
		super.attack( cell, callback );
		if (look.hdSheet() == null || look == HeroClass.TAMER || parent == null || ch == null || cell == ch.pos) return;
		HeroAttackFX fx = new HeroAttackFX( this, cell, look == HeroClass.VAMPIRE ? HeroAttackFX.SLASH : look == HeroClass.ELEMENTALIST ? HeroAttackFX.LEAF
				: look == HeroClass.MAGIC_KNIGHT ? HeroAttackFX.ETHER : HeroAttackFX.ALCHEMY );
		fx.brightness( 0.55f );
		parent.add( fx );
	}

	@Override
	public void onComplete( Animation anim ) {
		super.onComplete( anim );
		if (anim == zap) idle();
	}

	@Override
	public void die() {
		super.die();
		if (parent != null) emitter().start( ShadowParticle.UP, 0.04f, 24 );
	}

	//갈라진 그림자의 잔상: 겨눈 것이 터질 때 함께 쏘고 스러짐
	public void echo( int cell, int foe, ChampionStrike strike ){ GameScene.effect( new Echo( this, cell, foe, strike ) ); }

	private static class Echo extends MovieClip {
		private static final float FAINT = 0.55f, FADE = 0.4f;
		private final ChampionStrike strike;
		private final Animation shoot;
		private float time = 0;
		private boolean loosed = false;

		Echo( DarkShadowSprite look, int cell, int foe, ChampionStrike strike ){
			super();
			copy( look );
			scale.set( look.scale.x, look.scale.y );
			this.strike = strike;
			shoot = look.zap;
			play( look.idle );
			PointF p = look.worldToCamera( cell );
			x = p.x;
			y = p.y;
			flipHorizontal = foe % Dungeon.level.width() < cell % Dungeon.level.width();
			resetColor();   //맞아서 번쩍이던 빛이 옮아오지 않게
			brightness( DARK );
			alpha( 0 );
		}

		@Override
		public void update(){
			super.update();
			time += Game.elapsed;
			if (!loosed){
				alpha( FAINT * Math.min( 1f, time / FADE ) );
				if (strike.armed()) return;
				loosed = true;
				time = 0;
				play( shoot );
			}
			if (time >= FADE) killAndErase();
			else alpha( FAINT * (1f - time / FADE) );
		}
	}

	//영웅과 똑같은 모습이므로 영웅처럼 피를 흘리지 않음
	@Override
	public void bloodBurstA( PointF from, int damage ) {}
}
