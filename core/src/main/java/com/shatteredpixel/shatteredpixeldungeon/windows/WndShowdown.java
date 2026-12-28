/*
 * Shattered Pixel Dungeon 모드: 도박사 갑옷 기술 '쇼다운'의 창 (12-29)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.Hero;
import com.shatteredpixel.shatteredpixeldungeon.actors.hero.abilities.gambler.Showdown;
import com.shatteredpixel.shatteredpixeldungeon.items.armor.ClassArmor;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.ui.CasinoButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.Game;
import com.watabou.noosa.Image;
import com.watabou.noosa.NinePatch;
import com.watabou.noosa.PointerArea;
import com.watabou.noosa.audio.Sample;
import com.watabou.input.PointerEvent;

import java.util.ArrayList;

//1) 엎은 카드 다섯 장과 설명 — [패를 받는다]를 누르면 그때 충전을 쓰고 한 장씩 뒤집힘 (그 전에 닫으면 아무 일도 없음)
//2) 바꿀 카드를 눌러 고르고 [교환] 한 번, 또는 바로 [승부!]
//3) 창을 닫아도 승부로 침 (받은 패는 물릴 수 없음)
public class WndShowdown extends Window {

	private static final int WIDTH = 132, GAP = 3, BTN_H = 16;
	private static final int CW = 22, CH = 32, N = 5;
	private static final int PANEL_H = CH + 14;
	private static final float FLIP = 0.22f;

	private final Showdown ability;
	private final ClassArmor armor;
	private final Hero hero;

	private ArrayList<Showdown.Card> deck;
	private final Showdown.Card[] cards = new Showdown.Card[N];
	private final CardView[] views = new CardView[N];

	private enum State { READY, DEALT, DONE }
	private State state = State.READY;
	private boolean swapped = false, played = false;

	private final NinePatch panel, ribbon;
	private final RenderedTextBlock name, info;
	private final CasinoButton left, right;
	private final float textY;
	private float spacing;

	public WndShowdown( Showdown ability, ClassArmor armor, Hero hero ){
		super();
		this.ability = ability;
		this.armor = armor;
		this.hero = hero;
		width = (int) Math.min( WIDTH, PixelScene.uiCamera.width - chrome.marginHor() );

		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.titleCase( ability.name() ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( (width - title.width()) / 2f, 2 );
		PixelScene.align( title );
		add( title );

		float panelY = Math.round( title.bottom() + GAP );
		panel = new NinePatch( Assets.Interfaces.CASINO_UI, 0, 16, 24, 24, 6 );
		panel.x = 0; panel.y = panelY;
		panel.size( width, PANEL_H );
		add( panel );

		spacing = Math.min( CW + 3, (width - 8 - CW) / (float) (N - 1) );
		float x0 = Math.round( (width - (spacing * (N - 1) + CW)) / 2f );
		for (int i = 0; i < N; i++){
			views[i] = new CardView( i, Math.round( x0 + spacing * i ), panelY + 7 );
		}

		textY = panelY + PANEL_H + GAP;
		ribbon = new NinePatch( Assets.Interfaces.CASINO_UI, 24, 0, 20, 12, 5 );
		ribbon.visible = false;
		add( ribbon );
		name = PixelScene.renderTextBlock( "", 9 );
		name.hardlight( 0xFFE08A );
		add( name );
		info = PixelScene.renderTextBlock( "", 6 );
		info.align( RenderedTextBlock.CENTER_ALIGN );
		add( info );

		left = new CasinoButton( Messages.get( this, "deal" ) ){
			@Override
			protected void onClick() {
				if (state == State.READY) deal(); else if (state == State.DEALT) swap();
			}
		};
		add( left );
		right = new CasinoButton( Messages.get( this, "leave" ) ){
			@Override
			protected void onClick() {
				WndShowdown.this.hide();
			}
		};
		add( right );

		info.text( Messages.get( this, "rules", Showdown.REACH ), width );
		layoutText();
	}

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
		float by = Math.max( textY + 40, info.bottom() + GAP );
		if (left.visible){
			float half = (width - GAP) / 2f;
			left.setRect( 0, by, half, BTN_H );
			right.setRect( width - half, by, half, BTN_H );
		} else {
			right.setRect( Math.round( (width - 64) / 2f ), by, 64, BTN_H );
		}
		resize( width, (int) by + BTN_H );
	}

	private void deal(){
		ability.ante( armor, hero );
		deck = Showdown.deck( hero );
		for (int i = 0; i < N; i++){
			cards[i] = deck.remove( 0 );
			views[i].turn( cards[i], i * 0.12f );
		}
		state = State.DEALT;
		tell();
	}

	private void swap(){
		if (swapped) return;
		int k = 0;
		for (int i = 0; i < N; i++){
			if (!views[i].picked) continue;
			cards[i] = deck.remove( 0 );
			views[i].picked = false;
			views[i].turn( cards[i], k++ * 0.12f );
		}
		if (k == 0) return;
		swapped = true;
		tell();
	}

	private int picked(){
		int n = 0;
		for (CardView v : views) if (v.picked) n++;
		return n;
	}

	//지금 패와 할 수 있는 일
	private void tell(){
		Showdown.Hand h = Showdown.judge( cards );
		ribbon.visible = true;
		name.text( h.rank.title() );
		String s = Messages.get( this, "hand", Showdown.min( h.rank, hero ), Showdown.max( h.rank, hero ) )
				+ "\n" + Messages.get( this, "suit_" + h.key.suit );
		if (!swapped) s += "\n" + Messages.get( this, "pick" );
		info.text( s, width );
		left.visible = left.active = !swapped;
		left.text( Messages.get( this, "swap", picked() ) );
		left.enable( picked() > 0 );
		right.text( Messages.get( this, "play" ) );
		for (int i = 0; i < N; i++) views[i].glow = h.made.contains( cards[i] );
		layoutText();
	}

	@Override
	public void hide() {
		super.hide();
		if (state == State.DEALT && !played){
			played = true;
			state = State.DONE;
			ability.play( armor, hero, Showdown.judge( cards ) );
		}
	}

	@Override
	public synchronized void update() {
		super.update();
		float dt = Math.min( Game.elapsed, 0.05f );
		for (CardView v : views) v.step( dt );
	}

	//카드 한 장: 뒷면 → 옆으로 좁아졌다가 앞면
	private class CardView {
		final int index;
		final float x, y;
		final Image back, face, frame, rank, small, big;
		Showdown.Card card = null, next = null;
		float t = -1, wait = 0;
		boolean picked = false, glow = false;

		CardView( int index, float x, float y ){
			this.index = index;
			this.x = x;
			this.y = y;
			back = piece( 0, 0, CW, CH );
			face = piece( 22, 0, CW, CH );
			big = piece( 80, 0, 10, 10 );
			small = piece( 80, 12, 5, 5 );
			rank = piece( 0, 40, 6, 7 );
			frame = piece( 46, 0, 26, 36 );
			PointerArea touch = new PointerArea( x - 1, y - 4, Math.min( CW + 2, spacing ), CH + 8 ){
				@Override
				protected void onClick( PointerEvent event ) {
					tap();
				}
			};
			WndShowdown.this.add( touch );
			place( 0, 1 );
		}

		private Image piece( int px, int py, int w, int h ){
			Image i = new Image( Assets.Interfaces.POKER, px, py, w, h );
			WndShowdown.this.add( i );
			return i;
		}

		void tap(){
			if (state != State.DEALT || swapped || t >= 0 || wait > 0) return;
			picked = !picked;
			Sample.INSTANCE.play( Assets.Sounds.CLICK, 0.6f, picked ? 1.3f : 1f );
			tell();
		}

		void turn( Showdown.Card c, float delay ){
			next = c;
			wait = delay + 0.001f;
			t = -1;
		}

		void step( float dt ){
			if (wait > 0){
				wait -= dt;
				if (wait <= 0){
					t = 0;
					Sample.INSTANCE.play( Assets.Sounds.MISS, 0.5f, 1.8f );
				}
			} else if (t >= 0){
				t += dt;
				if (t >= FLIP / 2 && next != null){
					card = next;
					next = null;
				}
				if (t >= FLIP) t = -1;
			}
			place( picked ? 3 : 0, t < 0 ? 1 : Math.max( 0.08f, Math.abs( 1 - 2 * t / FLIP ) ) );
		}

		//lift: 골라 둔 카드는 조금 올라감, k: 보이는 너비
		private void place( int lift, float k ){
			boolean front = card != null;
			float cy = y - lift, cx = x + CW * (1 - k) / 2f;
			back.visible = !front;
			face.visible = front;
			Image base = front ? face : back;
			base.scale.x = k;
			base.x = cx; base.y = cy;
			boolean print = front && k > 0.6f;
			rank.visible = small.visible = big.visible = print;
			if (print){
				rank.frame( 6 * (card.number - 1), card.red() ? 48 : 40, 6, 7 );
				small.frame( 80 + 6 * card.suit, 12, 5, 5 );
				big.frame( 80 + 11 * card.suit, 0, 10, 10 );
				rank.x = x + 3; rank.y = cy + 3;
				small.x = x + 3; small.y = cy + 12;
				big.x = x + 9; big.y = cy + 17;
			}
			frame.visible = front && (picked || glow) && k == 1;
			if (picked) frame.hardlight( 0x8CD8FF ); else frame.resetColor();
			frame.x = x - 2; frame.y = cy - 2;
		}
	}
}
