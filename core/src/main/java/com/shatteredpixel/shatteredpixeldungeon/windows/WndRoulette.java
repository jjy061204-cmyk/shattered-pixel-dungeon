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
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins.Sector;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.glwrap.Texture;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

//판이 계속 돌고, 누르는 순간(손을 떼는 순간이 아님) 바늘 아래 칸이 결과가 됨.
//판을 직접 눌러도 멈춤. 결과는 누른 그 순간 화면에 보이던 각도로 정함 (멈춘 뒤에 판이 더 밀리지 않음)
public class WndRoulette extends Window {

	private static final int WIDTH = 124;
	private static final int RIM = 108;

	private final RouletteSpins rs;

	private RenderedTextBlock title, info, name, effect;
	private final Image rimA, rimB, wheel, hub, pointer;
	private RedButton btn;

	private boolean spinning = false;
	private boolean ignoreClick = false;
	private float angle;
	private float lightTimer = 0, celebrate = 0;
	private boolean lightPhase;
	private Sector shown = null;
	private float cx, cy;

	public WndRoulette( RouletteSpins rs ){
		super();
		this.rs = rs;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		add( title );

		info = PixelScene.renderTextBlock( "", 6 );
		add( info );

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

		PointerArea tap = new PointerArea( 0, 0, RIM, RIM ){
			@Override
			protected void onPointerDown( PointerEvent event ) {
				if (spinning) stop();
			}
		};
		add( tap );

		name = PixelScene.renderTextBlock( "", 9 );
		add( name );
		effect = PixelScene.renderTextBlock( "", 6 );
		add( effect );

		btn = new RedButton( "" ){
			@Override
			protected void onPointerDown() {
				super.onPointerDown();
				if (spinning){
					ignoreClick = true;
					stop();
				}
			}
			@Override
			protected void onClick() {
				if (ignoreClick){
					ignoreClick = false;
					return;
				}
				if (spinning) return;
				if (rs.canSpin()) start();
				else if (rs.spins <= 0 || Dungeon.hero == null || !Dungeon.hero.isAlive()) hide();
			}
		};
		add( btn );

		// ---- 배치 ----
		float pos = 2;
		title.setPos( (WIDTH - title.width()) / 2f, pos );
		pos = title.bottom() + 3;
		info.maxWidth( WIDTH );
		info.text( infoText() );
		info.setPos( (WIDTH - info.width()) / 2f, pos );
		pos = info.bottom() + 3;

		float rx = Math.round( (WIDTH - RIM) / 2f ), ry = Math.round( pos + 2 );
		rimA.x = rimB.x = rx; rimA.y = rimB.y = ry;
		cx = rx + RIM / 2f; cy = ry + RIM / 2f;
		wheel.x = cx - 96; wheel.y = cy - 96;
		hub.x = cx - 12; hub.y = cy - 12;
		pointer.x = cx - 6; pointer.y = ry - 3;
		tap.x = rx; tap.y = ry;
		pos = ry + RIM + 4;

		name.setPos( 0, pos );
		pos += 12;
		effect.maxWidth( WIDTH );
		effect.setPos( 0, pos );
		pos += 16;

		btn.setRect( 0, pos, WIDTH, 18 );
		resize( WIDTH, (int) btn.bottom() );

		angle = Random.Float( 360f );
		wheel.angle = angle;
		if (rs.canSpin()) start();
		else idle();
		showSector( Sector.at( -angle ), true );
	}

	private String infoText(){
		return Messages.get( this, "info", rs.spins, RouletteSpins.KILLS_PER_SPIN - rs.kills );
	}

	private void start(){
		spinning = true;
		btn.text( Messages.get( this, "stop" ) );
		btn.textColor( 0xFFFF44 );
		btn.enable( true );
		Sample.INSTANCE.play( Assets.Sounds.CLICK );
	}

	private void idle(){
		spinning = false;
		boolean more = rs.spins > 0;
		btn.text( Messages.get( this, more ? "again" : "close" ) );
		btn.textColor( 0xFFFFFF );
		btn.enable( !more || rs.canSpin() );
	}

	//누른 순간 보이던 각도 그대로 결과를 정함
	private void stop(){
		spinning = false;
		Sector s = Sector.at( -wheel.angle );
		ArrayList<Sector> got = rs.spin( s );
		showSector( s, true );
		if (got != null){
			celebrate = s == Sector.JACKPOT ? 2f : 1f;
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
		info.text( infoText() );
		info.setPos( (WIDTH - info.width()) / 2f, info.top() );
		idle();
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
		if (spinning){
			angle = (angle + RouletteSpins.wheelSpeed( Dungeon.hero ) * dt) % 360f;
			wheel.angle = angle;
			Sector s = Sector.at( -angle );
			if (s != shown){
				showSector( s, false );
				Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.25f, 1.4f );
			}
			lightTimer += dt;
			if (lightTimer > 0.15f){ lightTimer = 0; lightPhase = !lightPhase; }
		} else if (celebrate > 0){
			celebrate -= dt;
			lightTimer += dt;
			if (lightTimer > 0.07f){ lightTimer = 0; lightPhase = !lightPhase; }
		} else {
			lightPhase = false;
			//턴이 지나 다시 돌릴 수 있게 되면 버튼을 켬
			if (rs.spins > 0 && !btn.active && rs.canSpin()) btn.enable( true );
		}
		rimA.visible = !lightPhase;
		rimB.visible = lightPhase;
	}

	@Override
	public void onBackPressed() {
		//돌던 판은 그대로 두고 닫음 (횟수는 쓰지 않음)
		hide();
	}
}
