/*
 * Shattered Pixel Dungeon 모드: 패스트푸드점 세트 주문 창 (12-28)
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Assets;
import com.shatteredpixel.shatteredpixeldungeon.actors.mobs.npcs.ModernClerk;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.BurgerSet;
import com.shatteredpixel.shatteredpixeldungeon.items.modern.ModernCoin;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSpriteSheet;
import com.shatteredpixel.shatteredpixeldungeon.ui.Button;
import com.shatteredpixel.shatteredpixeldungeon.ui.CurrencyIndicator;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.audio.Sample;

import java.util.ArrayList;

//햄버거 하나에 사이드와 음료를 하나씩 골라 세트로 삼
public class WndBurgerSet extends Window {

	private static final int WIDTH_MAX = 124;
	private static final int CELL = 19;

	private final int WIDTH;
	private final ModernClerk clerk;
	private final int burger;
	private final WndModernShop owner;

	private int side, drink, amount = 1;

	private final ArrayList<Pick> sides = new ArrayList<>(), drinks = new ArrayList<>();
	private final RenderedTextBlock sideText, drinkText, amountText, totalText;
	private final RedButton minus, plus, pay;
	private final float amountPos;

	public WndBurgerSet( ModernClerk clerk, int burger, WndModernShop owner ){
		super();
		WIDTH = (int) Math.min( WIDTH_MAX, PixelScene.uiCamera.width - chrome.marginHor() );
		this.clerk = clerk;
		this.burger = burger;
		this.owner = owner;
		side = clerk.firstOf( "side" );
		drink = clerk.firstOf( "drink" );

		BurgerSet set = new BurgerSet( BurgerSet.kindOf( clerk.item( burger ) ) );
		IconTitle title = new IconTitle( new ItemSprite( set ), Messages.titleCase( set.name() ) );
		title.setRect( 0, 0, WIDTH, 0 );
		add( title );

		RenderedTextBlock info = PixelScene.renderTextBlock( clerk.txt( "set_info", Math.round( ModernClerk.SET_OFF * 100 ) ), 6 );
		info.maxWidth( WIDTH );
		info.setPos( 0, title.bottom() + 3 );
		add( info );
		float pos = info.bottom() + 5;

		sideText = PixelScene.renderTextBlock( 6 );
		sideText.setPos( 0, pos );
		add( sideText );
		pos = row( "side", sides, pos + 8 ) + 4;

		drinkText = PixelScene.renderTextBlock( 6 );
		drinkText.setPos( 0, pos );
		add( drinkText );
		pos = row( "drink", drinks, pos + 8 ) + 5;

		minus = new RedButton( "-" ){
			@Override
			protected void onClick() { amount--; refresh(); }
		};
		minus.setRect( 0, pos, 20, 16 );
		add( minus );
		amountText = PixelScene.renderTextBlock( 8 );
		add( amountText );
		plus = new RedButton( "+" ){
			@Override
			protected void onClick() { amount++; refresh(); }
		};
		plus.setRect( 50, pos, 20, 16 );
		add( plus );
		amountPos = pos;
		pos += 19;

		totalText = PixelScene.renderTextBlock( 6 );
		totalText.maxWidth( WIDTH );
		totalText.setPos( 0, pos );
		add( totalText );
		pos += 18;

		pay = new RedButton( "" ){
			@Override
			protected void onClick() {
				if (WndBurgerSet.this.clerk.buySet( WndBurgerSet.this.burger, side, drink, amount )){
					hide();
					WndBurgerSet.this.owner.refresh();
				}
			}
		};
		pay.icon( new ItemSprite( ItemSpriteSheet.MODERN_COIN ) );
		pay.setRect( 0, pos, WIDTH * 2 / 3 - 1, 18 );
		add( pay );

		RedButton cancel = new RedButton( clerk.txt( "cancel" ) ){
			@Override
			protected void onClick() { hide(); }
		};
		cancel.setRect( WIDTH * 2 / 3 + 1, pos, WIDTH - WIDTH * 2 / 3 - 1, 18 );
		add( cancel );

		resize( WIDTH, (int) Math.ceil( pos + 18 ) );
		refresh();
	}

	//고르는 칸 한 줄 (넘치면 다음 줄로), 아래 끝을 돌려줌
	private float row( String cat, ArrayList<Pick> into, float top ){
		float x = 0, y = top;
		for (int i : clerk.ofCat( cat )){
			if (x + CELL > WIDTH){
				x = 0;
				y += CELL + 1;
			}
			Pick p = new Pick( i, cat.equals( "side" ) );
			p.setRect( x, y, CELL, CELL );
			add( p );
			into.add( p );
			x += CELL + 1;
		}
		return y + CELL;
	}

	private void refresh(){
		amount = Math.max( 1, Math.min( amount, Math.max( 1, clerk.maxSets( burger, side, drink ) ) ) );

		sideText.text( clerk.txt( "set_side", Messages.titleCase( clerk.item( side ).name() ) ) );
		drinkText.text( clerk.txt( "set_drink", Messages.titleCase( clerk.item( drink ).name() ) ) );
		PixelScene.align( sideText );
		PixelScene.align( drinkText );
		for (Pick p : sides) p.select( p.index == side );
		for (Pick p : drinks) p.select( p.index == drink );

		amountText.text( clerk.txt( "amount", amount ) );
		amountText.setPos( 20 + (30 - amountText.width()) / 2f, amountPos + (16 - amountText.height()) / 2f );
		PixelScene.align( amountText );

		int apart = (clerk.price( burger ) + clerk.price( side ) + clerk.price( drink )) * amount;
		int total = clerk.setPrice( burger, side, drink ) * amount;
		int have = ModernCoin.count();
		totalText.text( clerk.txt( "set_total", apart, total, have ) );
		totalText.hardlight( total > have ? 0xFF6060 : 0xFFFFFF );

		pay.text( clerk.txt( "pay", total ) );
		pay.enable( total <= have );
		minus.enable( amount > 1 );
		plus.enable( amount < clerk.maxSets( burger, side, drink ) );
		CurrencyIndicator.showGold = true;
	}

	//사이드·음료 한 칸
	private class Pick extends Button {
		final int index;
		private final boolean isSide;
		private final ColorBlock edge, bg;
		private final ItemSprite icon;

		Pick( int index, boolean isSide ){
			super();
			this.index = index;
			this.isSide = isSide;
			edge = new ColorBlock( 1, 1, 0xFFFFFFFF );
			add( edge );
			bg = new ColorBlock( 1, 1, 0xFFEFE6D6 );
			add( bg );
			icon = new ItemSprite( clerk.item( index ) );
			add( icon );
			if (clerk.count( index ) <= 0){
				icon.alpha( 0.3f );
				active = false;
			}
		}

		void select( boolean on ){
			edge.hardlight( on ? 0xFFC428 : 0x5A4A3A );
			bg.hardlight( on ? 0xFFFFFF : 0xC4BAA8 );
		}

		@Override
		protected void layout() {
			super.layout();
			edge.x = x; edge.y = y;
			edge.size( width, height );
			bg.x = x + 1; bg.y = y + 1;
			bg.size( width - 2, height - 2 );
			icon.x = x + (width - icon.width()) / 2f;
			icon.y = y + (height - icon.height()) / 2f;
			PixelScene.align( icon );
		}

		@Override
		protected void onClick() {
			Sample.INSTANCE.play( Assets.Sounds.CLICK );
			if (isSide) side = index;
			else drink = index;
			WndBurgerSet.this.refresh();
		}

		@Override
		protected String hoverText() {
			return Messages.titleCase( clerk.item( index ).name() );
		}
	}
}
