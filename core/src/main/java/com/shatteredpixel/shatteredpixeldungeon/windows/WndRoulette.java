/*
 * Shattered Pixel Dungeon 모드: 하이 롤러의 룰렛 창
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins.Sector;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.glwrap.Texture;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

//도박사 갑옷 기술 '운명의 룰렛': 판이 빠르게 돌다가 천천히 멈춤. 멈출 칸은 기술을 쓸 때 이미 정해져 있고(무작위),
//바늘이 그 칸에 멈추면 버프를 받음. 도중에 닫거나 건너뛰어도 그 칸의 버프를 받음
public class WndRoulette extends Window {

	private static final int WIDTH = 124;
	private static final int RIM = 108;
	private static final float SPIN_TIME = 2.6f;

	private final Hero hero;
	private final Sector result;

	private RenderedTextBlock title, name, effect;
	private final Image rimA, rimB, wheel, hub, pointer;
	private RedButton btn;

	private float t = 0;
	private float startAngle, totalTurn;
	private boolean done = false, applied = false;
	private float lightTimer = 0, celebrate = 0;
	private boolean lightPhase;
	private Sector shown = null;
	private float cx, cy;

	public WndRoulette( Hero hero, Sector result ){
		super();
		this.hero = hero;
		this.result = result;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		add( title );

		rimA = new Image( Assets.Interfaces.ROULETTE );
		rimA.frame( 0, 0, RIM, RIM );
		rimB = new Image( Assets.Interfaces.ROULETTE );
		rimB.frame( RIM, 0, RIM, RIM );
		wheel = new Image( Assets.Interfaces.ROULETTE_WHEEL );
		wheel.texture.filter( Texture.LINEAR, Texture.LINEAR );
		wheel.scale.set( 0.5f );
		wheel.origin.set( 96, 96 );
		hub = new Image( Assets.Interfaces.ROULETTE );
		hub.frame( 216, 16, 24, 24 );
		pointer = new Image( Assets.Interfaces.ROULETTE );
		pointer.frame( 216, 0, 13, 16 );
		add( wheel );
		add( rimA );
		add( rimB );
		add( hub );
		add( pointer );

		name = PixelScene.renderTextBlock( "", 9 );
		add( name );
		effect = PixelScene.renderTextBlock( "", 6 );
		add( effect );

		btn = new RedButton( Messages.get( this, "skip" ) ){
			@Override
			protected void onClick() {
				if (!done) finish();
				else hide();
			}
		};
		add( btn );

		float pos = 2;
		title.setPos( (WIDTH - title.width()) / 2f, pos );
		pos = title.bottom() + 5;

		float rx = Math.round( (WIDTH - RIM) / 2f ), ry = Math.round( pos );
		rimA.x = rimB.x = rx; rimA.y = rimB.y = ry;
		cx = rx + RIM / 2f; cy = ry + RIM / 2f;
		wheel.x = cx - 96; wheel.y = cy - 96;
		hub.x = cx - 12; hub.y = cy - 12;
		pointer.x = cx - 6; pointer.y = ry - 3;
		pos = ry + RIM + 4;

		name.setPos( 0, pos );
		pos += 12;
		effect.maxWidth( WIDTH );
		effect.setPos( 0, pos );
		pos += 22;

		btn.setRect( 0, pos, WIDTH, 18 );
		resize( WIDTH, (int) btn.bottom() );

		//멈출 각도: 결과 칸 안쪽(가장자리 15%는 피함)
		float margin = result.width() * 0.15f;
		float local = result.start() + margin + Random.Float( result.width() - 2 * margin );
		startAngle = Random.Float( 360f );
		float end = ((-local) % 360f + 360f) % 360f;
		float diff = ((end - startAngle) % 360f + 360f) % 360f;
		totalTurn = diff + 360f * 4;
		wheel.angle = startAngle;
		showSector( Sector.at( -startAngle ), true );
		Sample.INSTANCE.play( Assets.Sounds.CLICK );
	}

	private void finish(){
		done = true;
		wheel.angle = startAngle + totalTurn;
		showSector( result, true );
		btn.text( Messages.get( this, "close" ) );
		if (!applied){
			applied = true;
			ArrayList<Sector> got = RouletteSpins.apply( hero, result );
			celebrate = result == Sector.JACKPOT ? 2f : 1f;
			if (got.size() > 1){
				StringBuilder sb = new StringBuilder();
				for (int i = 0; i < got.size(); i++){
					if (i > 0) sb.append( "\n" );
					sb.append( got.get( i ).title() ).append( ": " ).append( got.get( i ).effect() );
				}
				effect.text( sb.toString() );
				effect.setPos( (WIDTH - effect.width()) / 2f, effect.top() );
			}
		}
	}

	private void showSector( Sector s, boolean force ){
		if (s == shown && !force) return;
		shown = s;
		name.text( s.title() );
		name.hardlight( s.color );
		name.setPos( (WIDTH - name.width()) / 2f, name.top() );
		effect.text( s.effect() );
		effect.setPos( (WIDTH - effect.width()) / 2f, effect.top() );
	}

	@Override
	public synchronized void update() {
		super.update();
		float dt = Game.elapsed;
		if (!done){
			t += dt;
			float k = Math.min( 1f, t / SPIN_TIME );
			float ease = 1f - (1f - k) * (1f - k) * (1f - k);
			wheel.angle = startAngle + totalTurn * ease;
			Sector s = Sector.at( -wheel.angle );
			if (s != shown){
				showSector( s, false );
				Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.25f, 1.4f );
			}
			lightTimer += dt;
			if (lightTimer > 0.12f + 0.25f * k){ lightTimer = 0; lightPhase = !lightPhase; }
			if (k >= 1f) finish();
		} else if (celebrate > 0){
			celebrate -= dt;
			lightTimer += dt;
			if (lightTimer > 0.07f){ lightTimer = 0; lightPhase = !lightPhase; }
		} else {
			lightPhase = false;
		}
		rimA.visible = !lightPhase;
		rimB.visible = lightPhase;
	}

	@Override
	public void hide() {
		//도중에 닫아도 정해진 칸의 버프를 받음
		if (!applied) finish();
		super.hide();
	}
}
