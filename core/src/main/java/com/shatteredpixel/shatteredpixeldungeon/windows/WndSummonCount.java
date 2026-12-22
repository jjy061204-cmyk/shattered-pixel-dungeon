/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 소환 주문서를 원하는 장수만큼 한꺼번에 읽기 (12-22 밤)
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.TamingCapsule;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonScroll;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.Summoning;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.AmountPicker;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;

public class WndSummonCount extends Window {

	private RedButton go;

	//back이 있으면 (소환서 창에서 열었을 때) 끝나고 그 창을 다시 엶
	public WndSummonCount( final SummonScroll scroll, final TamingCapsule back ){
		super( 0, 0, SummonPane.windowChrome() );
		int W = PixelScene.landscape() ? 150 : 120;

		IconTitle title = new IconTitle( new ItemSprite( scroll ), Messages.get( WndSummonCount.class, "title" ) );
		title.setRect( 0, 0, W, 0 );
		add( title );

		SummonTome t = SummonTome.equipped( Dungeon.hero );
		float[] o = Summoning.odds( t == null ? 0 : t.mastery() );
		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( WndSummonCount.class, "odds", o[0], o[1], o[2], o[3], o[4] ), 6 );
		info.maxWidth( W );
		info.hardlight( 0xB8C4F0 );
		info.setPos( 0, title.bottom() + 3 );
		add( info );

		final AmountPicker pick = new AmountPicker( 1, scroll.quantity(), Math.min( 10, scroll.quantity() ) ){
			@Override
			protected void onChange(){ label( value() ); }
		};
		pick.setRect( 0, info.bottom() + 5, W, AmountPicker.HEIGHT );
		add( pick );

		go = new RedButton( "" ){
			@Override
			protected void onClick(){
				hide();
				scroll.readMany( Dungeon.hero, pick.value() );
				if (back != null) GameScene.show( new WndSummonBook( back ) );
			}
		};
		go.textColor( TITLE_COLOR );
		go.setRect( 0, pick.bottom() + 3, W * 0.62f, 18 );
		add( go );
		RedButton no = new RedButton( Messages.get( WndSummonCount.class, "cancel" ) ){
			@Override
			protected void onClick(){
				hide();
				if (back != null) GameScene.show( new WndSummonBook( back ) );
			}
		};
		no.setRect( go.right() + 2, go.top(), W - go.right() - 2, 18 );
		add( no );
		label( pick.value() );
		resize( W, (int) go.bottom() );
	}

	private void label( int n ){
		go.text( Messages.get( WndSummonCount.class, "go", n ) );
	}
}
