/*
 * Shattered Pixel Dungeon 모드: 하이 롤러의 슬롯머신 창 (12-20 2판: 사용자가 준 GPT 슬롯머신 그림을 도트로)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots;
import com.shatteredpixel.shatteredpixeldungeon.actors.buffs.HighRollerSlots.Symbol;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.shatteredpixel.shatteredpixeldungeon.windows.WndRoulette.CasinoButton;
import com.watabou.input.PointerEvent;
import com.watabou.noosa.BitmapText;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//슬롯머신 몸체(interfaces/slot_machine.png, tools/art-src/platinum/slot_machine.py)의 뚫린 릴 창 셋 뒤에 릴을 그림.
//레버(단추로도, 레버를 눌러도)를 당기면 레버가 내려갔다 올라오고 릴이 돌다 왼쪽부터 멈춤.
//빨간 판(원본 그림의 단추 자리)에는 건 금화와 받은 칩이 뜸. 결과는 당기는 순간 정해지고 칩도 곧바로 들어옴
public class WndSlots extends Window {

	private static final int WIDTH = 130;
	private static final int SYM = 20;      //릴 그림 한 칸 (slots.png: 왼쪽 26칸 너비 띠 = 릴 면 + 그림)
	private static final int REEL_W = 26;
	private static final int MX = 1;                  //몸체 왼쪽 자리
	private static final int BODY_W = 108, BODY_H = 106, LEVER_W = 20;
	//릴 창 (x0,y0,x1,y1, 몸체 안 좌표, 끝 칸 포함)
	private static final int[][] WINDOWS = { { 18, 32, 43, 73 }, { 45, 32, 70, 73 }, { 72, 32, 97, 73 } };
	//꼭대기 전구 가운데 (몸체 안 좌표)
	private static final int[][] BULBS = { { 10, 26 }, { 13, 18 }, { 21, 13 }, { 38, 10 }, { 48, 6 },
			{ 67, 6 }, { 79, 10 }, { 96, 13 }, { 103, 18 }, { 106, 26 } };
	//빨간 판 안쪽 (건 금화·받은 칩 표시)
	private static final int PANEL_X0 = 15, PANEL_X1 = 98, PANEL_Y = 80;

	//릴 그림 차례 (interfaces/slots.png 왼쪽 줄, 아래에 처음 셋을 한 번 더 그려 이어 돌게 함)
	public static final Symbol[] STRIP = {
			Symbol.CHERRY, Symbol.BELL, Symbol.BAR, Symbol.CHERRY, Symbol.CLOVER, Symbol.BELL,
			Symbol.SEVEN, Symbol.CHERRY, Symbol.BAR, Symbol.PLATINUM, Symbol.BELL, Symbol.CLOVER };
	private static final int STRIP_H = STRIP.length * SYM;

	private final HighRollerSlots slots;
	private static int betIndex = 1;

	private RenderedTextBlock info, result;
	private final Image[] reels = new Image[3];
	private final int[] winH = new int[3];
	private final float[] reelTop = new float[3], reelStart = new float[3], reelDist = new float[3], reelTime = new float[3];
	private final Image[] bulbOff = new Image[BULBS.length], bulbGlow = new Image[BULBS.length];
	private Image lever;
	private ColorBlock payline;
	private BitmapText lcdBet, lcdWin;
	private CasinoButton[] betBtns = new CasinoButton[HighRollerSlots.BETS.length];
	private CasinoButton btnSpin, btnTable, btnShop;

	private boolean animating = false;
	private float t, leverT = -1, life = 0, winFlash = 0;
	private HighRollerSlots.Result pending;

	public WndSlots( HighRollerSlots slots ){
		super();
		this.slots = slots;

		// ── 릴 (몸체 뒤) ──
		for (int i = 0; i < 3; i++){
			int[] w = WINDOWS[i];
			int ww = w[2] - w[0] + 1;
			winH[i] = w[3] - w[1] + 1;
			ColorBlock felt = new ColorBlock( ww, winH[i], 0xFFF4EEDC );
			felt.x = MX + w[0]; felt.y = w[1];
			add( felt );
			reels[i] = new Image( Assets.Interfaces.SLOTS );
			reels[i].x = MX + w[0] + (ww - REEL_W) / 2; reels[i].y = w[1];
			reelTop[i] = centerTop( Random.Int( STRIP.length ) );
			setReel( i );
			add( reels[i] );
		}

		// ── 몸체 · 레버 · 전구 ──
		Image body = new Image( Assets.Interfaces.SLOT_MACHINE, 0, 0, BODY_W, BODY_H );
		body.x = MX; body.y = 0;
		add( body );
		payline = new ColorBlock( WINDOWS[2][2] - WINDOWS[0][0] + 1, 1, 0xAAE02838 );
		payline.x = MX + WINDOWS[0][0]; payline.y = WINDOWS[0][1] + winH[0] / 2;
		add( payline );
		lever = new Image( Assets.Interfaces.SLOT_MACHINE, BODY_W, 0, LEVER_W, BODY_H );
		lever.x = MX + BODY_W; lever.y = 0;
		add( lever );
		for (int i = 0; i < BULBS.length; i++){
			bulbGlow[i] = new Image( Assets.Interfaces.ROULETTE_PX, 118, 0, 7, 7 );
			bulbGlow[i].x = MX + BULBS[i][0] - 3; bulbGlow[i].y = BULBS[i][1] - 3;
			add( bulbGlow[i] );
			bulbOff[i] = new Image( Assets.Interfaces.SLOT_MACHINE, BODY_W + LEVER_W * 3, 0, 5, 5 );
			bulbOff[i].x = MX + BULBS[i][0] - 2; bulbOff[i].y = BULBS[i][1] - 2;
			add( bulbOff[i] );
		}
		PointerArea leverTap = new PointerArea( MX + BODY_W, 10, LEVER_W, 70 ){
			@Override
			protected void onClick( PointerEvent event ) {
				pull();
			}
		};
		add( leverTap );

		//빨간 판 글자
		lcdBet = new BitmapText( PixelScene.pixelFont );
		lcdBet.hardlight( 0xFFD860 );
		add( lcdBet );
		lcdWin = new BitmapText( PixelScene.pixelFont );
		add( lcdWin );

		float pos = BODY_H + 3;
		info = PixelScene.renderTextBlock( "", 6 );
		add( info );
		info.setPos( 0, pos );
		pos += 9;

		result = PixelScene.renderTextBlock( Messages.get( this, "ready" ), 7 );
		result.hardlight( 0xB8A8B8 );
		add( result );
		result.setPos( 0, pos );
		pos += 17;

		int n = HighRollerSlots.BETS.length;
		float bw = (WIDTH - (n - 1) * 2) / (float) n;
		for (int i = 0; i < n; i++){
			final int idx = i;
			betBtns[i] = new CasinoButton( Integer.toString( HighRollerSlots.BETS[i] ), 6 ){
				@Override
				protected void onClick() {
					if (animating) return;
					betIndex = idx;
					refresh();
				}
			};
			betBtns[i].setRect( Math.round( i * (bw + 2) ), pos, Math.round( bw ), 13 );
			add( betBtns[i] );
		}
		pos += 15;

		btnSpin = new CasinoButton( "", 7 ){
			@Override
			protected void onClick() {
				pull();
			}
		};
		btnSpin.setRect( 0, pos, WIDTH, 16 );
		add( btnSpin );
		pos += 18;

		btnTable = new CasinoButton( Messages.get( this, "table" ), 6 ){
			@Override
			protected void onClick() {
				GameScene.show( new WndMessage( payTable() ) );
			}
		};
		btnTable.setRect( 0, pos, WIDTH / 2 - 1, 13 );
		add( btnTable );
		btnShop = new CasinoButton( Messages.get( this, "shop" ), 6 ){
			@Override
			protected void onClick() {
				if (animating) return;
				GameScene.show( new WndPlatinumShop() );
			}
		};
		btnShop.setRect( WIDTH / 2 + 1, pos, WIDTH / 2 - 1, 13 );
		add( btnShop );
		pos += 13;

		resize( WIDTH, (int) pos );
		if (betIndex >= n) betIndex = 0;
		refresh();
		setLcd( 0, false );
	}

	//릴 창 가운데에 STRIP[k]가 오는 띠 위치
	private float centerTop( int k ){
		return k * SYM + SYM / 2f - winH[0] / 2f;
	}

	private void setReel( int i ){
		float top = ((reelTop[i] % STRIP_H) + STRIP_H) % STRIP_H;
		top = Math.round( top );
		reels[i].frame( reels[i].texture.uvRectBySize( 0, top, REEL_W, winH[i] ) );
	}

	private int bet(){
		return HighRollerSlots.BETS[ betIndex ];
	}

	private void setLcd( int chips, boolean show ){
		lcdBet.text( "BET " + bet() );
		lcdBet.measure();
		lcdBet.x = MX + PANEL_X0; lcdBet.y = PANEL_Y;
		lcdWin.text( show ? (chips > 0 ? "WIN " + chips : "LOSE") : "" );
		lcdWin.measure();
		lcdWin.hardlight( chips > 0 ? 0xD8F0FF : 0xFF8A8A );
		lcdWin.x = MX + PANEL_X1 - lcdWin.width(); lcdWin.y = PANEL_Y;
		PixelScene.align( lcdBet );
		PixelScene.align( lcdWin );
	}

	private void refresh(){
		info.text( Messages.get( this, "info", Dungeon.gold, Dungeon.platinum ) );
		info.setPos( (WIDTH - info.width()) / 2f, info.top() );
		for (int i = 0; i < betBtns.length; i++){
			betBtns[i].textColor( i == betIndex ? 0xFFFF66 : 0xB89A8A );
			betBtns[i].enable( Dungeon.gold >= HighRollerSlots.BETS[i] || i == betIndex );
		}
		btnSpin.text( Messages.get( this, "pull", bet() ) );
		btnSpin.enable( !animating && slots.canSpin( bet() ) );
		if (!animating) setLcd( 0, false );
	}

	private void pull(){
		if (animating || !slots.canSpin( bet() )) return;
		pending = slots.spin( bet() );
		if (pending == null) return;
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 1f, 1.2f );
		animating = true;
		t = 0; leverT = 0;
		result.text( Messages.get( this, "spinning" ) );
		result.hardlight( 0xB8A8B8 );
		result.setPos( (WIDTH - result.width()) / 2f, result.top() );
		for (int i = 0; i < 3; i++){
			int k;
			do { k = Random.Int( STRIP.length ); } while (STRIP[k] != pending.reels[i]);
			float target = ((centerTop( k ) % STRIP_H) + STRIP_H) % STRIP_H;
			reelTime[i] = 0.95f + 0.4f * i;
			float start = ((reelTop[i] % STRIP_H) + STRIP_H) % STRIP_H;
			float base = ((target - start) % STRIP_H + STRIP_H) % STRIP_H;
			int loops = Math.max( 1, Math.round( (420f * reelTime[i] - base) / STRIP_H ) );
			reelStart[i] = start;
			reelDist[i] = base + loops * STRIP_H;
		}
		refresh();
	}

	private void finishSpin(){
		animating = false;
		HighRollerSlots.Result r = pending;
		pending = null;
		if (r == null) return;
		String syms = r.reels[0].title() + " · " + r.reels[1].title() + " · " + r.reels[2].title();
		String line;
		if (r.chips > 0){
			line = Messages.get( this, "win", syms, r.chips );
			result.hardlight( r.mult >= 20f ? 0xFFE060 : (r.mult >= 5f ? 0xD8F0FF : 0xFFFFFF) );
			winFlash = r.mult >= 5f ? 2.4f : 1.0f;
		} else {
			line = r.cashback > 0 ? Messages.get( this, "lose_cashback", syms, r.cashback ) : Messages.get( this, "lose", syms );
			result.hardlight( 0x999999 );
		}
		result.text( line );
		result.maxWidth( WIDTH );
		result.setPos( (WIDTH - result.width()) / 2f, result.top() );
		HighRollerSlots.playWin( r.mult );
		refresh();
		setLcd( r.chips, true );
	}

	private String payTable(){
		StringBuilder sb = new StringBuilder( Messages.get( this, "table_head", HighRollerSlots.GOLD_PER_CHIP ) );
		for (int i = Symbol.values().length - 1; i >= 0; i--){
			Symbol s = Symbol.values()[i];
			sb.append( "\n" ).append( Messages.get( this, "table_triple", s.title(), fmt( s.triple ) ) );
		}
		sb.append( "\n" ).append( Messages.get( this, "table_cherry2", fmt( HighRollerSlots.CHERRY_PAIR ) ) );
		sb.append( "\n" ).append( Messages.get( this, "table_pair", fmt( HighRollerSlots.PAIR ) ) );
		sb.append( "\n" ).append( Messages.get( this, "table_cherry1", fmt( HighRollerSlots.ONE_CHERRY ) ) );
		return sb.toString();
	}

	private static String fmt( float f ){
		return f == Math.round( f ) ? Integer.toString( Math.round( f ) ) : Float.toString( f );
	}

	private void setBulbs( boolean[] on ){
		for (int i = 0; i < BULBS.length; i++){
			bulbOff[i].visible = !on[i];
			bulbGlow[i].visible = on[i];
		}
	}

	@Override
	public synchronized void update() {
		super.update();
		float dt = Math.min( Game.elapsed, 0.05f );
		life += dt;

		//레버: 올림 → 반쯤 → 내림 → 반쯤 → 올림
		if (leverT >= 0){
			leverT += dt;
			int f;
			if (leverT < 0.06f) f = 1;
			else if (leverT < 0.2f) f = 2;
			else if (leverT < 0.3f) f = 1;
			else { f = 0; leverT = -1; }
			lever.frame( BODY_W + f * LEVER_W, 0, LEVER_W, BODY_H );
		}

		boolean[] on = new boolean[BULBS.length];
		if (animating){
			t += dt;
			boolean all = true;
			for (int i = 0; i < 3; i++){
				float k = Math.min( 1f, t / reelTime[i] );
				if (k < 1f) all = false;
				float ease = 1f - (1f - k) * (1f - k);
				float before = reelTop[i];
				reelTop[i] = reelStart[i] + reelDist[i] * ease;
				setReel( i );
				if (k >= 1f && before != reelTop[i]) Sample.INSTANCE.play( Assets.Sounds.STEP, 1f, 0.8f );
			}
			//빠르게 쫓아 도는 전구
			int c = (int) (life * 14f);
			for (int i = 0; i < on.length; i++) on[i] = (i + c) % 3 == 0;
			if (all) finishSpin();
		} else if (winFlash > 0){
			winFlash -= dt;
			boolean b = ((int) (winFlash * 8f)) % 2 == 0;
			for (int i = 0; i < on.length; i++) on[i] = b;
			payline.alpha( b ? 1f : 0.3f );
			if (winFlash <= 0) payline.alpha( 1f );
		} else {
			//천천히 번갈아
			int c = (int) (life * 2f);
			for (int i = 0; i < on.length; i++) on[i] = (i + c) % 2 == 0;
			//턴이 지나 다시 당길 수 있게 되면 단추를 켬
			if (!btnSpin.active && slots.canSpin( bet() )) refresh();
		}
		setBulbs( on );
	}
}
