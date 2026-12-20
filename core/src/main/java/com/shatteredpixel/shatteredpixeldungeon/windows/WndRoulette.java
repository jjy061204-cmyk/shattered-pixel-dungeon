/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '운명의 룰렛' 창 (12-20 2판)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.RouletteSpins.Sector;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

//모두 게임 안 1배 도트 (tools/art-src/roulette/roulette_px.py). 판은 5도마다 미리 찍어 둔 72장을 갈아 끼워 돌림
//(빨리 돌 때는 아이콘 없이 칸 색만 번진 판 72장). 판이 멈추는 각도도 5도 단위.
//1) 뒤로 살짝 당겼다가 2) 빠르게 돌며 점점 느려지고 3) 정해 둔 칸에 멈춤.
//칸막이 핀이 바늘을 지날 때마다 바늘이 튕기고 딸깍 소리, 테두리 전구는 판 빠르기에 맞춰 쫓아 돌고,
//멈추면 당첨 칸이 빛나며 전구가 한꺼번에 깜빡임. 멈출 칸은 기술을 쓸 때 이미 정해져 있고,
//도중에 닫거나 건너뛰어도 그 칸의 버프를 받음
public class WndRoulette extends Window {

	private static final float RIM_R = 56f;           //테두리 바깥 반지름
	private static final float BULB_R = 51.9f;        //전구 자리 반지름
	private static final int FRAME = 98;              //판 한 장 크기 (roulette_frames.png 12칸 x 12줄)
	private static final int BULBS = 24;
	private static final float WINDUP = 0.3f, SPIN = 3.4f;

	private final Hero hero;
	private final Sector result;

	private RenderedTextBlock title, name, effect;
	private Image wheel, spot, rim, hub, pointer;
	private final Image[] bulbOn = new Image[BULBS], glows = new Image[BULBS];
	private NinePatch ribbon;
	private CasinoButton btn;

	private float t = 0, startAngle, totalTurn, prevAngle;
	private boolean done = false, applied = false;
	private float pAngle = 0, pVel = 0, clickCool = 0;
	private float chase = 0, celebrate = 0, life = 0;
	private float cx, cy;
	private int width;
	private float textX, textW;
	private float ribbonY, effectY;

	public WndRoulette( Hero hero, Sector result ){
		super();
		this.hero = hero;
		this.result = result;

		land = PixelScene.landscape() && PixelScene.uiCamera.width >= 230;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );

		float wheelTop;
		if (!land){
			width = 124;
			title.setPos( (width - title.width()) / 2f, 2 );
			wheelTop = Math.round( title.bottom() + 7 );
			cx = width / 2f;
			textX = 0; textW = width;
		} else {
			width = 120 + 100;
			wheelTop = 6;
			cx = 60;
			textX = 124; textW = width - 124;
			title.setPos( textX + (textW - title.width()) / 2f, 4 );
		}
		cy = wheelTop + RIM_R;

		buildWheel();
		add( title );

		ribbon = new NinePatch( Assets.Interfaces.ROULETTE_PX, 170, 32, 20, 12, 5 );
		ribbon.visible = false;
		add( ribbon );
		name = PixelScene.renderTextBlock( "", 9 );
		add( name );
		effect = PixelScene.renderTextBlock( Messages.get( this, "spinning" ), 6 );
		effect.hardlight( 0xB8A8B8 );
		effect.maxWidth( (int) textW );
		add( effect );

		btn = new CasinoButton( Messages.get( this, "skip" ) ){
			@Override
			protected void onClick() {
				if (!done) finish();
				else hide();
			}
		};
		add( btn );

		float y;
		if (!land){
			y = cy + RIM_R + 4;
			ribbonY = y;
			y += 16;
			effectY = y;
			y += 22;
			btn.setRect( Math.round( (width - 64) / 2f ), y, 64, 15 );
			resize( width, (int) btn.bottom() + 1 );
		} else {
			ribbonY = title.bottom() + 10;
			effectY = ribbonY + 18;
			btn.setRect( Math.round( textX + (textW - 64) / 2f ), cy + RIM_R - 16, 64, 15 );
			resize( width, (int) (cy + RIM_R + 2) );
		}
		layoutText();

		//멈출 각도: 결과 칸 안쪽(가장자리 6도는 피함)의 5도 단위 자리 가운데 하나 (판 그림이 5도마다 있음)
		ArrayList<Integer> stops = new ArrayList<>();
		for (int k = 0; k < 72; k++){
			float l = k * 5f;
			if (l >= result.start() + 6f && l <= result.start() + result.width() - 6f) stops.add( k );
		}
		float local = stops.isEmpty() ? result.start() + result.width() / 2f : stops.get( Random.Int( stops.size() ) ) * 5f;
		startAngle = Random.Int( 72 ) * 5f;
		float end = ((-local) % 360f + 360f) % 360f;
		float diff = ((end - startAngle) % 360f + 360f) % 360f;
		totalTurn = diff + 360f * 5;
		setAngle( startAngle );
		prevAngle = startAngle;
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 1f, 0.8f );
	}

	private void buildWheel(){
		wheel = new Image( Assets.Interfaces.ROULETTE_FRAMES, 0, 0, FRAME, FRAME );
		wheel.x = cx - FRAME / 2; wheel.y = cy - FRAME / 2;
		spot = new Image( Assets.Interfaces.ROULETTE_SPOT );
		spot.x = wheel.x; spot.y = wheel.y;
		spot.visible = false;
		rim = new Image( Assets.Interfaces.ROULETTE_PX, 0, 0, 112, 112 );
		rim.x = cx - 56; rim.y = cy - 56;
		hub = new Image( Assets.Interfaces.ROULETTE_PX, 112, 32, 26, 26 );
		hub.x = cx - 13; hub.y = cy - 13;
		pointer = new Image( Assets.Interfaces.ROULETTE_PX, 112 + 3 * 24, 8, 24, 24 );
		pointer.x = cx - 12; pointer.y = (cy - 52) - 6;

		add( wheel ); add( spot ); add( rim );
		for (int i = 0; i < BULBS; i++){
			double a = Math.toRadians( i * 360f / BULBS );
			float bx = cx + BULB_R * (float) Math.sin( a ), by = cy - BULB_R * (float) Math.cos( a );
			glows[i] = new Image( Assets.Interfaces.ROULETTE_PX, 118, 0, 7, 7 );
			glows[i].x = Math.round( bx - 3.5f ); glows[i].y = Math.round( by - 3.5f );
			Image off = new Image( Assets.Interfaces.ROULETTE_PX, 112, 0, 3, 3 );
			off.x = Math.round( bx - 1.5f ); off.y = Math.round( by - 1.5f );
			bulbOn[i] = new Image( Assets.Interfaces.ROULETTE_PX, 115, 0, 3, 3 );
			bulbOn[i].x = off.x; bulbOn[i].y = off.y;
			add( glows[i] ); add( off ); add( bulbOn[i] );
		}
		add( hub );
		add( pointer );
		setLights( 0 );
	}

	private float shownAngle;
	private boolean fastFrames;

	//판 그림: 5도 단위 가장 가까운 장 (빠르면 번진 판)
	private void setAngle( float a ){
		shownAngle = a;
		int k = Math.round( a / 5f ) % 72;
		if (k < 0) k += 72;
		if (fastFrames) k += 72;
		wheel.frame( (k % 12) * FRAME, (k / 12) * FRAME, FRAME, FRAME );
	}

	//phase: -2 모두 켬, -3 모두 끔, 그 밖은 네 칸마다 하나 (쫓아 도는 불빛)
	private void setLights( int phase ){
		for (int i = 0; i < BULBS; i++){
			boolean on;
			if (phase == -2) on = true;
			else if (phase == -3) on = false;
			else on = ((i + phase) % 4 + 4) % 4 == 0;
			bulbOn[i].visible = on;
			glows[i].visible = on;
		}
	}

	private boolean land;

	private void layoutText(){
		name.setPos( textX + (textW - name.width()) / 2f, ribbonY + 3 );
		PixelScene.align( name );
		float rw = Math.max( 60, name.width() + 18 );
		ribbon.size( rw, 14 );
		ribbon.x = textX + (textW - rw) / 2f; ribbon.y = ribbonY;
		effect.maxWidth( (int) textW );
		effect.setPos( textX + (textW - effect.width()) / 2f, effectY );
		PixelScene.align( effect );
		//결과 줄이 많으면(잭팟 다섯 줄) 단추를 아래로 내리고 창을 늘림
		if (!land && btn != null){
			float by = Math.max( effectY + 22, effect.bottom() + 5 );
			if (Math.abs( by - btn.top() ) > 0.5f){
				btn.setPos( btn.left(), by );
				resize( width, (int) btn.bottom() + 1 );
			}
		} else if (land && btn != null && effect.bottom() + 4 > btn.top()){
			btn.setPos( btn.left(), effect.bottom() + 4 );
			resize( width, (int) Math.max( height, btn.bottom() + 1 ) );
		}
	}

	private void finish(){
		done = true;
		fastFrames = false;
		setAngle( startAngle + totalTurn );
		pVel -= 120;
		if (!applied){
			applied = true;
			ArrayList<String> got = RouletteSpins.apply( hero, result );
			celebrate = result == Sector.JACKPOT ? 3f : 1.6f;
			name.text( result.title() );
			name.hardlight( result.color );
			ribbon.visible = true;
			StringBuilder sb = new StringBuilder();
			for (int i = 0; i < got.size(); i++){
				if (i > 0) sb.append( "\n" );
				sb.append( got.get( i ) );
			}
			effect.text( sb.toString() );
			effect.hardlight( 0xF4E8D8 );
			layoutText();
			spot.visible = true;
		}
		btn.text( Messages.get( this, "close" ) );
	}

	@Override
	public synchronized void update() {
		super.update();
		float dt = Math.min( Game.elapsed, 0.05f );
		life += dt;
		clickCool -= dt;

		if (!done){
			t += dt;
			float a;
			boolean end = false;
			if (t < WINDUP){
				float k = t / WINDUP;
				a = startAngle - 16f * (float) Math.sin( k * Math.PI / 2 );
			} else {
				float k = Math.min( 1f, (t - WINDUP) / SPIN );
				float inv = 1f - k;
				float ease = 1f - inv * inv * inv * inv;
				a = startAngle - 16f + (totalTurn + 16f) * ease;
				end = k >= 1f;
			}
			float speed = Math.abs( a - prevAngle ) / Math.max( dt, 0.001f );
			//핀(칸막이)이 바늘을 지날 때: 바늘이 튕기고 딸깍
			float prevU = -prevAngle, curU = -a;
			int crossed = 0;
			for (Sector s : Sector.values()){
				float b = s.start();
				crossed += Math.abs( (int) Math.floor( (prevU - b) / 360f ) - (int) Math.floor( (curU - b) / 360f ) );
			}
			if (crossed > 0){
				float kick = Math.min( 28f, 6f + speed * 0.02f );
				pVel -= kick * 14f * (a >= prevAngle ? 1 : -1);
				if (clickCool <= 0){
					Sample.INSTANCE.play( Assets.Sounds.CLICK, Math.min( 1f, 0.35f + speed / 1500f ), 1.1f + Random.Float( 0.2f ) );
					clickCool = 0.035f;
				}
			}
			fastFrames = speed > 520f;
			setAngle( a );
			prevAngle = a;
			chase += speed * dt / 20f;
			setLights( (int) chase );
			if (end) finish();
		} else {
			if (celebrate > 0){
				celebrate -= dt;
				float period = result == Sector.JACKPOT ? 0.08f : 0.13f;
				boolean on = ((int) (celebrate / period)) % 2 == 0;
				setLights( celebrate <= 0 ? -2 : (on ? -2 : -3) );
			} else {
				//천천히 두 갈래로 번갈아
				setLights( ((int) (life * 2.5f)) % 2 == 0 ? 0 : 2 );
			}
			if (spot.visible){
				spot.alpha( ((int) (life * 5f)) % 2 == 0 ? 1f : 0.45f );
			}
		}

		//바늘 용수철
		pVel += (-260f * pAngle - 14f * pVel) * dt;
		pAngle += pVel * dt;
		pAngle = Math.max( -34f, Math.min( 10f, pAngle ) );
		//바늘: -30·-20·-10·0·+10도 다섯 장 가운데 가장 가까운 장
		int pi = Math.max( 0, Math.min( 4, Math.round( (pAngle + 30f) / 10f ) ) );
		pointer.frame( 112 + pi * 24, 8, 24, 24 );
	}

	@Override
	public void hide() {
		//도중에 닫아도 정해진 칸의 버프를 받음
		if (!applied) finish();
		super.hide();
		//혼돈·속임수·기적은 창이 닫힌 뒤에 터짐 (보이게)
		RouletteSpins.firePending();
	}

	//빨간 옻칠 + 금테 카지노 단추 (도트 나인패치, 슬롯머신 창도 씀)
	public static class CasinoButton extends Button {
		private NinePatch bg;
		private RenderedTextBlock label;

		public CasinoButton( String text ){
			super();
			bg = new NinePatch( Assets.Interfaces.ROULETTE_PX, 138, 32, 16, 12, 4 );
			add( bg );
			label = PixelScene.renderTextBlock( text, 7 );
			label.hardlight( 0xFFE8A0 );
			add( label );
		}

		public void text( String s ){
			label.text( s );
			layout();
		}

		public void textColor( int c ){
			label.hardlight( c );
		}

		private boolean enabled = true;
		public void enable( boolean on ){
			enabled = on;
			active = on;
			bg.alpha( on ? 1f : 0.45f );
			label.alpha( on ? 1f : 0.45f );
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y;
			bg.size( width, height );
			label.setPos( x + (width - label.width()) / 2f, y + (height - label.height()) / 2f );
			PixelScene.align( label );
		}

		@Override
		protected void onPointerDown() {
			bg.brightness( 0.8f );
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
		}

		public CasinoButton( String text, int size ){
			this( text );
			remove( label );
			label = PixelScene.renderTextBlock( text, size );
			label.hardlight( 0xFFE8A0 );
			add( label );
		}

		@Override
		protected void onPointerUp() {
			bg.resetColor();
		}
	}
}
