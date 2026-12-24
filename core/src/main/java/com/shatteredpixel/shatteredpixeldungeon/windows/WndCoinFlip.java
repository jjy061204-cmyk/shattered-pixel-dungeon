/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '운명의 동전' 창 (12-24)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.CoinFlip.Face;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.FateCoin;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.CasinoButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;

//모두 게임 안 1배 도트 (interfaces/coin.png · casino_ui.png, tools/art-src/coin/coin_px.py)
//1) 동전이 두 면을 번갈아 보여 주며 고르기를 기다림 — 여기서 닫으면 아무것도 쓰지 않음
//2) 면을 고르면 그 면이 위로 간 채 튕겨 올라가 돌다가 떨어져 두 번 튐 (떨어질 면은 고르는 순간 정해짐)
//3) 멎는 순간 FateCoin.settle: 충전·턴·버프 또는 손해. 도는 중에 닫거나 바깥을 누르면 곧바로 멎음
public class WndCoinFlip extends Window {

	private static final int WIDTH = 124, PANEL_H = 84, CELL = 44, FRAMES = 16;
	private static final int TEXT_H = 41, BTN_H = 18, GAP = 4;
	private static final float RISE = 34;                         //꼭대기 높이
	private static final float FLY = 1.15f, HOP1 = 0.26f, HOP2 = 0.16f;
	private static final int TURNS = 5;                           //떨어질 때까지 도는 바퀴

	private enum State { CHOOSE, FLY, DONE }

	private final FateCoin ability;
	private final ClassArmor armor;
	private final Hero hero;

	private State state = State.CHOOSE;
	private Face guess, landed;

	private final int width;
	private final float restX, restY, textY;
	private final Image coin, shadow;
	private final NinePatch panel, ribbon;
	private final RenderedTextBlock name, info;
	private final CasinoButton heads, tails, btn;
	private final Image[] sparks = new Image[6];
	//동전 둘레 반짝임 자리 (동전 칸 안 좌표)
	private static final int[][] SPARK_AT = { { 2, 6 }, { 38, 2 }, { 42, 26 }, { 0, 30 }, { 20, -3 }, { 34, 38 } };

	private float t = 0, life = 0;
	private int hops = 0;

	public WndCoinFlip( FateCoin ability, ClassArmor armor, Hero hero ){
		super();
		this.ability = ability;
		this.armor = armor;
		this.hero = hero;
		width = (int) Math.min( WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 2 );
		PixelScene.align( title );
		add( title );

		float panelY = Math.round( title.bottom() + GAP );
		panel = new NinePatch( Assets.Interfaces.CASINO_UI, 0, 16, 24, 24, 6 );
		panel.x = 0; panel.y = panelY;
		panel.size( width, PANEL_H );
		add( panel );

		restX = Math.round( (width - CELL) / 2f );
		restY = panelY + PANEL_H - CELL - 6;
		shadow = new Image( Assets.Interfaces.CASINO_UI, 32, 16, 30, 7 );
		add( shadow );
		coin = new Image( Assets.Interfaces.COIN, 0, 0, CELL, CELL );
		add( coin );
		for (int i = 0; i < sparks.length; i++){
			sparks[i] = new Image( Assets.Interfaces.CASINO_UI, 72, 0, 5, 5 );
			sparks[i].x = restX + SPARK_AT[i][0] - 2;
			sparks[i].y = restY + SPARK_AT[i][1] - 2;
			sparks[i].visible = false;
			add( sparks[i] );
		}

		textY = panelY + PANEL_H + GAP;
		ribbon = new NinePatch( Assets.Interfaces.CASINO_UI, 24, 0, 20, 12, 5 );
		ribbon.visible = false;
		add( ribbon );
		name = PixelScene.renderTextBlock( "", 9 );
		add( name );
		info = PixelScene.renderTextBlock( "", 6 );
		info.align( RenderedTextBlock.CENTER_ALIGN );
		add( info );

		heads = faceButton( Face.HEADS );
		tails = faceButton( Face.TAILS );
		btn = new CasinoButton( Messages.get( this, "skip" ) ){
			@Override
			protected void onClick() {
				onBackPressed();
			}
		};
		add( btn );
		btn.visible = btn.active = false;

		info.text( Messages.get( this, "choose", Math.round( 100 * CoinFlip.chance( hero ) ),
				CoinFlip.WIN_BOONS, CoinFlip.hpLoss( hero ), CoinFlip.goldLoss() ), width );
		layoutText();
		setCoin( 0, 0 );
	}

	private CasinoButton faceButton( final Face f ){
		CasinoButton b = new CasinoButton( f.title() ){
			@Override
			protected void onClick() {
				toss( f );
			}
		};
		b.icon( new Image( Assets.Interfaces.CASINO_UI, f == Face.HEADS ? 48 : 60, 0, 12, 12 ) );
		add( b );
		return b;
	}

	//글자와 단추 자리. 글이 자리보다 길면 창을 늘림
	private void layoutText(){
		float y = textY;
		if (ribbon.visible){
			name.setPos( (width - name.width()) / 2f, y + 3 );
			PixelScene.align( name );
			ribbon.size( Math.max( 60, name.width() + 18 ), 14 );
			ribbon.x = Math.round( (width - ribbon.width()) / 2f ); ribbon.y = y;
			y += 18;
		}
		info.setPos( (width - info.width()) / 2f, y );
		PixelScene.align( info );
		float by = Math.max( textY + TEXT_H, info.bottom() + GAP );
		float half = (width - GAP) / 2f;
		heads.setRect( 0, by, half, BTN_H );
		tails.setRect( width - half, by, half, BTN_H );
		btn.setRect( Math.round( (width - 64) / 2f ), by, 64, BTN_H );
		resize( width, (int) by + BTN_H );
	}

	private void setCoin( int frame, float height ){
		int f = ((frame % FRAMES) + FRAMES) % FRAMES;
		coin.frame( (f % 8) * CELL, (f / 8) * CELL, CELL, CELL );
		coin.x = restX;
		coin.y = restY - Math.round( height );
		int s = height < 8 ? 0 : height < 22 ? 1 : 2;
		int w = s == 0 ? 30 : s == 1 ? 22 : 14, h = s == 0 ? 7 : s == 1 ? 5 : 3;
		shadow.frame( 32, 16 + s * 8, w, h );
		shadow.x = Math.round( (width - w) / 2f );
		shadow.y = restY + CELL - 3 - h / 2;
	}

	private static int faceFrame( Face f ){
		return f == Face.HEADS ? 0 : FRAMES / 2;
	}

	private void toss( Face f ){
		if (state != State.CHOOSE) return;
		guess = f;
		landed = CoinFlip.toss( hero, f );
		state = State.FLY;
		t = 0;
		hops = 0;
		heads.visible = heads.active = false;
		tails.visible = tails.active = false;
		btn.visible = btn.active = true;
		info.text( Messages.get( this, "flying", f.title() ), width );
		layoutText();
		Sample.INSTANCE.play( Assets.Sounds.GOLD, 1f, 1.5f );
	}

	private void finish(){
		state = State.DONE;
		life = 0;
		setCoin( faceFrame( landed ), 0 );
		boolean won = guess == landed;
		ArrayList<String> got = ability.settle( armor, hero, guess, landed );
		name.text( Messages.get( this, won ? "won" : "lost", landed.title() ) );
		name.hardlight( won ? landed.color : 0xFF6A5A );
		ribbon.visible = true;
		StringBuilder sb = new StringBuilder();
		for (String s : got){
			if (sb.length() > 0) sb.append( "\n" );
			sb.append( s );
		}
		info.text( sb.toString(), width );
		if (!won){
			coin.brightness( 0.55f );
			panel.hardlight( 1f, 0.72f, 0.66f );
		}
		btn.text( Messages.get( this, "close" ) );
		layoutText();
	}

	@Override
	public synchronized void update() {
		super.update();
		float dt = Math.min( Game.elapsed, 0.05f );
		life += dt;

		if (state == State.CHOOSE){
			//0.8초 멈춰 한 면을 보여 주고 0.45초 동안 뒤집힘
			float half = 1.25f, p = life % (half * 2);
			int base = p < half ? 0 : FRAMES / 2;
			float q = p % half;
			setCoin( base + (q < 0.8f ? 0 : (int) ((q - 0.8f) / 0.45f * 8)), 0 );

		} else if (state == State.FLY){
			t += dt;
			float height;
			if (t < FLY)                    height = arc( t / FLY, RISE );
			else if (t < FLY + HOP1)        height = arc( (t - FLY) / HOP1, 7 );
			else if (t < FLY + HOP1 + HOP2) height = arc( (t - FLY - HOP1) / HOP2, 2 );
			else { finish(); return; }
			int hop = t < FLY ? 0 : t < FLY + HOP1 ? 1 : 2;
			if (hop != hops){
				hops = hop;
				Sample.INSTANCE.play( Assets.Sounds.GOLD, hop == 1 ? 0.8f : 0.4f, 1.1f + 0.2f * hop );
			}
			//첫 번째로 바닥에 닿을 때까지 돌고, 마지막 조금은 튀면서 멎음
			int total = TURNS * FRAMES + (landed == guess ? 0 : FRAMES / 2);
			float k = Math.min( 1f, t / (FLY + HOP1) ), inv = 1f - k;
			setCoin( faceFrame( guess ) + Math.round( total * (1f - (float) Math.pow( inv, 1.5 )) ), height );

		} else {
			boolean won = guess == landed;
			for (int i = 0; i < sparks.length; i++){
				sparks[i].visible = won && ((int) (life * 6f) + i * 5) % sparks.length < 2;
			}
			//틀리면 동전이 잠깐 부르르 떪
			if (!won) coin.x = restX + (life < 0.35f ? ((int) (life * 30f) % 2 == 0 ? 1 : -1) : 0);
		}
	}

	private static float arc( float p, float top ){
		return 4 * top * p * (1 - p);
	}

	@Override
	public void onBackPressed() {
		//도는 중에는 닫히지 않고 바로 결과를 보여 줌
		if (state == State.FLY) finish();
		else super.onBackPressed();
	}

	@Override
	public void hide() {
		if (state == State.FLY) finish();
		super.hide();
	}
}
