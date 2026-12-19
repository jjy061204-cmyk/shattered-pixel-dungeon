/*
 * Shattered Pixel Dungeon 모드: 하이 롤러의 슬롯머신 창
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
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.audio.Sample;
import com.watabou.utils.Random;

//릴 셋이 돌다가 왼쪽부터 차례로 멈춤. 결과는 레버를 당기는 순간 정해지고 칩도 곧바로 들어옴
public class WndSlots extends Window {

	private static final int WIDTH = 130;
	private static final int SYM = 16;
	//릴 그림 차례 (interfaces/slots.png 왼쪽 줄, 아래에 처음 셋을 한 번 더 그려 이어 돌게 함)
	public static final Symbol[] STRIP = {
			Symbol.CHERRY, Symbol.BELL, Symbol.BAR, Symbol.CHERRY, Symbol.CLOVER, Symbol.BELL,
			Symbol.SEVEN, Symbol.CHERRY, Symbol.BAR, Symbol.PLATINUM, Symbol.BELL, Symbol.CLOVER };
	private static final int STRIP_H = STRIP.length * SYM;

	private final HighRollerSlots slots;
	private static int betIndex = 1;

	private RenderedTextBlock title, info, result;
	private final Image[] reels = new Image[3];
	private final float[] reelTop = new float[3], reelStart = new float[3], reelDist = new float[3], reelTime = new float[3];
	private ColorBlock payline;
	private RedButton[] betBtns = new RedButton[HighRollerSlots.BETS.length];
	private RedButton btnSpin, btnTable, btnShop;

	private boolean animating = false;
	private float t;
	private HighRollerSlots.Result pending;
	private float flash = 0;

	public WndSlots( HighRollerSlots slots ){
		super();
		this.slots = slots;

		title = PixelScene.renderTextBlock( Messages.titleCase( Messages.get( this, "title" ) ), 9 );
		title.hardlight( TITLE_COLOR );
		add( title );
		info = PixelScene.renderTextBlock( "", 6 );
		add( info );

		float pos = 2;
		title.setPos( (WIDTH - title.width()) / 2f, pos );
		pos = title.bottom() + 3;
		info.setPos( 0, pos );
		pos += 10;

		//릴 상자: 검은 바탕 + 금 테두리
		int boxW = 6 + 32 * 3 + 4 * 2 + 6, boxH = 104;
		float bx = Math.round( (WIDTH - boxW) / 2f ), by = pos;
		ColorBlock bg = new ColorBlock( boxW, boxH, 0xFF1A1014 );
		bg.x = bx; bg.y = by;
		add( bg );
		for (int i = 0; i < 3; i++){
			ColorBlock felt = new ColorBlock( 32, 96, 0xFFF4EEDC );
			felt.x = bx + 6 + i * 36; felt.y = by + 4;
			add( felt );
			reels[i] = new Image( Assets.Interfaces.SLOTS );
			reels[i].scale.set( 2f );
			reels[i].x = felt.x; reels[i].y = felt.y;
			reelTop[i] = Random.Int( STRIP.length ) * SYM;
			setReel( i );
			add( reels[i] );
			//릴 위아래 그늘
			ColorBlock shadeT = new ColorBlock( 32, 10, 0x55000000 );
			shadeT.x = felt.x; shadeT.y = felt.y;
			add( shadeT );
			ColorBlock shadeB = new ColorBlock( 32, 10, 0x55000000 );
			shadeB.x = felt.x; shadeB.y = felt.y + 86;
			add( shadeB );
		}
		int gold = 0xFFD8A830, goldD = 0xFF8A6418;
		addBlock( bx, by, boxW, 2, gold );
		addBlock( bx, by + boxH - 2, boxW, 2, goldD );
		addBlock( bx, by, 2, boxH, gold );
		addBlock( bx + boxW - 2, by, 2, boxH, goldD );
		payline = new ColorBlock( boxW - 4, 2, 0xAAE02838 );
		payline.x = bx + 2; payline.y = by + 4 + 47;
		add( payline );
		pos = by + boxH + 4;

		result = PixelScene.renderTextBlock( "", 7 );
		add( result );
		result.setPos( 0, pos );
		pos += 14;

		int n = HighRollerSlots.BETS.length;
		float bw = (WIDTH - (n - 1) * 2) / (float) n;
		for (int i = 0; i < n; i++){
			final int idx = i;
			betBtns[i] = new RedButton( Integer.toString( HighRollerSlots.BETS[i] ), 7 ){
				@Override
				protected void onClick() {
					if (animating) return;
					betIndex = idx;
					refresh();
				}
			};
			betBtns[i].setRect( i * (bw + 2), pos, bw, 16 );
			add( betBtns[i] );
		}
		pos += 18;

		btnSpin = new RedButton( "" ){
			@Override
			protected void onClick() {
				pull();
			}
		};
		btnSpin.setRect( 0, pos, WIDTH, 18 );
		add( btnSpin );
		pos += 20;

		btnTable = new RedButton( Messages.get( this, "table" ), 7 ){
			@Override
			protected void onClick() {
				GameScene.show( new WndMessage( payTable() ) );
			}
		};
		btnTable.setRect( 0, pos, WIDTH / 2f - 1, 18 );
		add( btnTable );
		btnShop = new RedButton( Messages.get( this, "shop" ), 7 ){
			@Override
			protected void onClick() {
				if (animating) return;
				GameScene.show( new WndPlatinumShop() );
			}
		};
		btnShop.setRect( WIDTH / 2f + 1, pos, WIDTH / 2f - 1, 18 );
		add( btnShop );
		pos += 18;

		resize( WIDTH, (int) pos );
		if (betIndex >= n) betIndex = 0;
		refresh();
	}

	private void addBlock( float x, float y, int w, int h, int c ){
		ColorBlock b = new ColorBlock( w, h, c );
		b.x = x; b.y = y;
		add( b );
	}

	private void setReel( int i ){
		float top = ((reelTop[i] % STRIP_H) + STRIP_H) % STRIP_H;
		reels[i].frame( reels[i].texture.uvRectBySize( 0, top, SYM, SYM * 3 ) );
	}

	private int bet(){
		return HighRollerSlots.BETS[ betIndex ];
	}

	private void refresh(){
		info.text( Messages.get( this, "info", Dungeon.gold, Dungeon.platinum ) );
		info.setPos( (WIDTH - info.width()) / 2f, info.top() );
		for (int i = 0; i < betBtns.length; i++){
			betBtns[i].textColor( i == betIndex ? 0xFFFF44 : 0xCCCCCC );
			betBtns[i].enable( Dungeon.gold >= HighRollerSlots.BETS[i] || i == betIndex );
		}
		btnSpin.text( Messages.get( this, "pull", bet() ) );
		btnSpin.enable( !animating && slots.canSpin( bet() ) );
	}

	private void pull(){
		if (animating || !slots.canSpin( bet() )) return;
		pending = slots.spin( bet() );
		if (pending == null) return;
		Sample.INSTANCE.play( Assets.Sounds.UNLOCK, 1f, 1.2f );
		animating = true;
		t = 0;
		result.text( "" );
		for (int i = 0; i < 3; i++){
			//결과 그림이 가운데 줄에 오는 자리 (같은 그림이 여럿이면 아무 데나)
			int k;
			do { k = Random.Int( STRIP.length ); } while (STRIP[k] != pending.reels[i]);
			float target = ((k - 1 + STRIP.length) % STRIP.length) * SYM;
			reelTime[i] = 0.8f + 0.4f * i;
			float start = ((reelTop[i] % STRIP_H) + STRIP_H) % STRIP_H;
			float base = ((target - start) % STRIP_H + STRIP_H) % STRIP_H;
			int loops = Math.max( 1, Math.round( (450f * reelTime[i] - base) / STRIP_H ) );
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
			if (r.mult >= 5f) flash = 1.2f;
		} else {
			line = r.cashback > 0 ? Messages.get( this, "lose_cashback", syms, r.cashback ) : Messages.get( this, "lose", syms );
			result.hardlight( 0x999999 );
		}
		result.text( line );
		result.maxWidth( WIDTH );
		result.setPos( (WIDTH - result.width()) / 2f, result.top() );
		HighRollerSlots.playWin( r.mult );
		refresh();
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

	@Override
	public synchronized void update() {
		super.update();
		float dt = Game.elapsed;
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
			if (all) finishSpin();
		} else {
			if (flash > 0){
				flash -= dt;
				payline.alpha( (flash * 6) % 1f > 0.5f ? 1f : 0.3f );
				if (flash <= 0) payline.alpha( 1f );
			}
			//턴이 지나 다시 당길 수 있게 되면 버튼을 켬
			if (!btnSpin.active && slots.canSpin( bet() )) refresh();
		}
	}
}
