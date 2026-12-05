/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 도박사의 카드덱: 카드 목록 창 (스크롤)
 *  카드마다 이름(카드 색) · 적에게 던질 때 · 자신에게 쓸 때를 따로 줄로 보여 줌
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.items.artifacts.GamblerDeck;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.ScrollPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;
import com.watabou.noosa.ui.Component;

public class WndDeckCards extends Window {

	private static final int WIDTH = 125;
	private static final int HEIGHT_P = 170;
	private static final int HEIGHT_L = 130;

	public WndDeckCards( GamblerDeck deck ) {
		super();

		int height = PixelScene.landscape() ? HEIGHT_L : HEIGHT_P;
		resize( WIDTH, height );

		// ── 제목 (스크롤 밖) ──
		ItemSprite icon = new ItemSprite( deck );
		icon.x = 0;
		icon.y = 0;
		add( icon );
		RenderedTextBlock title = PixelScene.renderTextBlock( Messages.get( GamblerDeck.class, "cards_window" ), 9 );
		title.hardlight( TITLE_COLOR );
		title.setPos( icon.width() + 4, (icon.height() - title.height()) / 2f );
		add( title );
		float top = Math.max( icon.height(), title.height() ) + 3;
		ColorBlock line = new ColorBlock( WIDTH, 1, 0xFF222222 );
		line.y = top - 2;
		add( line );

		ScrollPane pane = new ScrollPane( new Component() );
		add( pane );
		pane.setRect( 0, top, WIDTH, height - top );
		Component content = pane.content();

		String enemyLbl = Messages.get( GamblerDeck.class, "cards_enemy" );
		String selfLbl = Messages.get( GamblerDeck.class, "cards_self" );
		String bothLbl = Messages.get( GamblerDeck.class, "cards_both" );

		float y = 1;
		boolean first = true;
		for (GamblerDeck.Card c : GamblerDeck.Card.values()){
			if (!first){
				ColorBlock sep = new ColorBlock( WIDTH, 1, 0xFF333333 );
				sep.y = y;
				content.add( sep );
				y += 3;
			}
			first = false;

			RenderedTextBlock name = PixelScene.renderTextBlock( c.title(), 7 );
			name.hardlight( c.color() );
			name.setPos( 0, y );
			content.add( name );
			y = name.bottom() + 2;

			if (c.enemyDesc().equals( c.selfDesc() )){
				y = addLine( content, bothLbl, c.enemyDesc(), y );
			} else {
				y = addLine( content, enemyLbl, c.enemyDesc(), y );
				y = addLine( content, selfLbl, c.selfDesc(), y );
			}
			y += 2;
		}
		content.setSize( WIDTH, y );
		pane.scrollTo( 0, 0 );
	}

	//"적에게" 같은 머리말(노란색) + 설명
	private float addLine( Component content, String label, String text, float y ){
		RenderedTextBlock t = PixelScene.renderTextBlock( 6 );
		t.text( "_" + label + "_ " + text, WIDTH - 4 );
		t.setPos( 4, y );
		content.add( t );
		return t.bottom() + 1;
	}
}
