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
import com.shatteredpixel.shatteredpixeldungeon.sprites.HeroSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.glwrap.Texture;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

import java.util.ArrayList;

//판은 3배로 그린 그림을 1/3로 줄여 그림 (tools/art-src/roulette/roulette2.py).
//1) 뒤로 살짝 당겼다가 2) 빠르게 돌며 점점 느려지고(빠를 때는 흐림판을 겹침) 3) 정해 둔 칸에 멈춤.
//칸막이 핀이 바늘을 지날 때마다 바늘이 튕기고 딸깍 소리, 테두리 전구는 판 빠르기에 맞춰 쫓아 돌고,
//멈추면 당첨 칸이 빛나며 전구가 한꺼번에 깜빡임. 멈출 칸은 기술을 쓸 때 이미 정해져 있고,
//도중에 닫거나 건너뛰어도 그 칸의 버프를 받음
public class WndRoulette extends Window {

	private static final float S = 1f / 3f;           //그림 배율
	private static final float RIM_R = 56f;           //테두리 바깥 반지름 (게임 안)
	private static final float BULB_R = 155f / 3f;    //전구 자리 반지름
	private static final int BULBS = 24;
	private static final float WINDUP = 0.3f, SPIN = 3.4f;

	private final Hero hero;
	private final Sector result;

	private RenderedTextBlock title, name, effect;
	private Image wheel, blur, wedge, gloss, rim, hub, pointer;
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

		boolean land = PixelScene.landscape() && PixelScene.uiCamera.width >= 230;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );

		float wheelTop;
		if (!land){
			width = 124;
			title.setPos( (width - title.width()) / 2f, 2 );
			wheelTop = title.bottom() + 7;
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

		ribbon = new NinePatch( Assets.Interfaces.ROULETTE_PARTS, 282, 0, 48, 24, 8 );
		ribbon.scale.set( S );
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
			btn.setRect( (width - 72) / 2f, y, 72, 18 );
			resize( width, (int) btn.bottom() + 1 );
		} else {
			ribbonY = title.bottom() + 10;
			effectY = ribbonY + 18;
			btn.setRect( textX + (textW - 72) / 2f, cy + RIM_R - 18, 72, 18 );
			resize( width, (int) (cy + RIM_R + 2) );
		}
		layoutText();

		//멈출 각도: 결과 칸 안쪽(가장자리 18%는 피함)
		float margin = result.width() * 0.18f;
		float local = result.start() + margin + Random.Float( result.width() - 2 * margin );
		startAngle = Random.Float( 360f );
		float end = ((-local) % 360f + 360f) % 360f;
		float diff = ((end - startAngle) % 360f + 360f) % 360f;
		totalTurn = diff + 360f * 5;
		setAngle( startAngle );
		prevAngle = startAngle;
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 1f, 0.8f );
	}

	private Image part( String tx, int x, int y, int w, int h, float ox, float oy ){
		Image i = new Image( tx, x, y, w, h );
		i.scale.set( S );
		i.origin.set( ox, oy );
		HeroSprite.smooth( i.texture, S );
		return i;
	}

	private void buildWheel(){
		wheel = part( Assets.Interfaces.ROULETTE_WHEEL, 0, 0, 288, 288, 144, 144 );
		wheel.texture.filter( Texture.LINEAR, Texture.LINEAR );
		blur = part( Assets.Interfaces.ROULETTE_BLUR, 0, 0, 288, 288, 144, 144 );
		blur.texture.filter( Texture.LINEAR, Texture.LINEAR );
		blur.alpha( 0 );
		int wx = result == Sector.JACKPOT ? 288 : 0;
		wedge = part( Assets.Interfaces.ROULETTE_WEDGE, wx, 0, 288, 288, 144, 144 );
		wedge.texture.filter( Texture.LINEAR, Texture.LINEAR );
		wedge.visible = false;
		gloss = part( Assets.Interfaces.ROULETTE_PARTS, 224, 30, 288, 288, 144, 144 );
		rim = part( Assets.Interfaces.ROULETTE_RIM, 0, 0, 336, 336, 168, 168 );
		hub = part( Assets.Interfaces.ROULETTE_PARTS, 126, 0, 96, 96, 48, 48 );
		pointer = part( Assets.Interfaces.ROULETTE_PARTS, 78, 0, 48, 66, 24, 10 );

		for (Image i : new Image[]{ wheel, blur, wedge, gloss }){ i.x = cx - 144; i.y = cy - 144; }
		rim.x = cx - 168; rim.y = cy - 168;
		hub.x = cx - 48; hub.y = cy - 48;
		pointer.x = cx - 24; pointer.y = (cy - 59) - 10;

		add( wheel ); add( blur ); add( wedge ); add( gloss ); add( rim );
		for (int i = 0; i < BULBS; i++){
			double a = Math.toRadians( i * 360f / BULBS );
			float bx = cx + BULB_R * (float) Math.sin( a ), by = cy - BULB_R * (float) Math.cos( a );
			glows[i] = part( Assets.Interfaces.ROULETTE_PARTS, 36, 0, 42, 42, 21, 21 );
			glows[i].x = bx - 21; glows[i].y = by - 21;
			Image off = part( Assets.Interfaces.ROULETTE_PARTS, 0, 0, 18, 18, 9, 9 );
			off.x = bx - 9; off.y = by - 9;
			bulbOn[i] = part( Assets.Interfaces.ROULETTE_PARTS, 18, 0, 18, 18, 9, 9 );
			bulbOn[i].x = bx - 9; bulbOn[i].y = by - 9;
			add( glows[i] ); add( off ); add( bulbOn[i] );
		}
		add( hub );
		add( pointer );
		setLights( 0 );
	}

	private void setAngle( float a ){
		wheel.angle = a;
		blur.angle = a;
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

	private void layoutText(){
		name.setPos( textX + (textW - name.width()) / 2f, ribbonY + 3 );
		PixelScene.align( name );
		float rw = Math.max( 60, name.width() + 18 );
		ribbon.size( rw / S, 15 / S );
		ribbon.x = textX + (textW - rw) / 2f; ribbon.y = ribbonY;
		effect.maxWidth( (int) textW );
		effect.setPos( textX + (textW - effect.width()) / 2f, effectY );
		PixelScene.align( effect );
	}

	private void finish(){
		done = true;
		setAngle( startAngle + totalTurn );
		blur.alpha( 0 );
		pVel -= 120;
		if (!applied){
			applied = true;
			ArrayList<Sector> got = RouletteSpins.apply( hero, result );
			celebrate = result == Sector.JACKPOT ? 3f : 1.6f;
			name.text( result.title() );
			name.hardlight( result.color );
			ribbon.visible = true;
			if (got.size() > 1){
				StringBuilder sb = new StringBuilder();
				for (int i = 0; i < got.size(); i++){
					if (i > 0) sb.append( "\n" );
					sb.append( "_" ).append( got.get( i ).title() ).append( "_ " ).append( got.get( i ).effect() );
				}
				effect.text( sb.toString() );
			} else {
				effect.text( result.effect() );
			}
			effect.hardlight( 0xF4E8D8 );
			layoutText();
			wedge.visible = true;
			wedge.angle = wheel.angle + result.start() + result.width() / 2f;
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
			setAngle( a );
			prevAngle = a;
			blur.alpha( Math.max( 0f, Math.min( 0.85f, (speed - 220f) / 700f ) ) );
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
			if (wedge.visible){
				wedge.alpha( 0.55f + 0.35f * (float) Math.sin( life * 6f ) );
				wedge.angle = wheel.angle + result.start() + result.width() / 2f;
			}
		}

		//바늘 용수철
		pVel += (-260f * pAngle - 14f * pVel) * dt;
		pAngle += pVel * dt;
		pAngle = Math.max( -34f, Math.min( 10f, pAngle ) );
		pointer.angle = pAngle;
	}

	@Override
	public void hide() {
		//도중에 닫아도 정해진 칸의 버프를 받음
		if (!applied) finish();
		super.hide();
	}

	//빨간 옻칠 + 금테 카지노 단추
	private static class CasinoButton extends Button {
		private NinePatch bg;
		private RenderedTextBlock label;

		CasinoButton( String text ){
			super();
			bg = new NinePatch( Assets.Interfaces.ROULETTE_PARTS, 222, 0, 30, 24, 7 );
			bg.scale.set( S );
			HeroSprite.smooth( bg.texture, S );
			add( bg );
			label = PixelScene.renderTextBlock( text, 8 );
			label.hardlight( 0xFFE8A0 );
			add( label );
		}

		void text( String s ){
			label.text( s );
			layout();
		}

		@Override
		protected void layout() {
			super.layout();
			bg.x = x; bg.y = y;
			bg.size( width / S, height / S );
			label.setPos( x + (width - label.width()) / 2f, y + (height - label.height()) / 2f - 0.5f );
			PixelScene.align( label );
		}

		@Override
		protected void onPointerDown() {
			bg.brightness( 0.8f );
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
		}

		@Override
		protected void onPointerUp() {
			bg.resetColor();
		}
	}
}
