/*
 * Mirror Pixel Dungeon (Shattered Pixel Dungeon 모드)
 * 『이차원 소환서』 계약 창: 가방의 주문서 가운데 바칠 것을 골라(종류마다 장수 −/+) 소환 주문서로 바꿈
 *  - 5장마다 소환 주문서 한 장, 남는 장수는 소환서에 쌓여 다음으로 이어짐
 *  - 종류가 많으면 쪽을 넘겨 봄
 */

package com.shatteredpixel.shatteredpixeldungeon.windows;

import com.shatteredpixel.shatteredpixeldungeon.Dungeon;
import com.shatteredpixel.shatteredpixeldungeon.items.Item;
import com.shatteredpixel.shatteredpixeldungeon.items.scrolls.Scroll;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.ContractRing;
import com.shatteredpixel.shatteredpixeldungeon.items.summoner.SummonTome;
import com.shatteredpixel.shatteredpixeldungeon.messages.Messages;
import com.shatteredpixel.shatteredpixeldungeon.scenes.GameScene;
import com.shatteredpixel.shatteredpixeldungeon.scenes.PixelScene;
import com.shatteredpixel.shatteredpixeldungeon.sprites.ItemSprite;
import com.shatteredpixel.shatteredpixeldungeon.ui.IconButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.Icons;
import com.shatteredpixel.shatteredpixeldungeon.ui.RedButton;
import com.shatteredpixel.shatteredpixeldungeon.ui.RenderedTextBlock;
import com.shatteredpixel.shatteredpixeldungeon.ui.Window;
import com.watabou.noosa.ColorBlock;

import java.util.ArrayList;
import java.util.LinkedHashMap;

public class WndContract extends Window {

	private static final int ROW = 18;
	private static final int PER_PAGE = 6;

	private final SummonTome tome;
	private final LinkedHashMap<Item, Integer> picks;
	private final int page;

	public WndContract( SummonTome tome ){
		this( tome, new LinkedHashMap<Item, Integer>(), 0 );
	}

	private WndContract( SummonTome tome, LinkedHashMap<Item, Integer> picks, int page ){
		super( 0, 0, com.shatteredpixel.shatteredpixeldungeon.ui.SummonPane.windowChrome() );
		this.tome = tome;
		this.picks = picks;
		int W = (int) Math.min( PixelScene.landscape() ? 170 : 130, PixelScene.uiCamera.width - chrome.marginHor() );

		ArrayList<Item> scrolls = new ArrayList<>();
		for (Item it : Dungeon.hero.belongings){
			if (it instanceof Scroll && it.quantity() > 0) scrolls.add( it );
		}
		int pages = Math.max( 1, (scrolls.size() + PER_PAGE - 1) / PER_PAGE );
		this.page = Math.max( 0, Math.min( pages - 1, page ) );

		IconTitle title = new IconTitle( new ItemSprite( tome ), Messages.titleCase( Messages.get( WndContract.class, "title" ) ) );
		title.setRect( 0, 0, W, 0 );
		add( title );
		float y = title.bottom() + 2;

		RenderedTextBlock info = PixelScene.renderTextBlock( Messages.get( WndContract.class, "info", ContractRing.PER_SCROLL ), 6 );
		info.maxWidth( W );
		info.setPos( 0, y );
		add( info );
		y = info.bottom() + 3;

		if (scrolls.isEmpty()){
			RenderedTextBlock none = PixelScene.renderTextBlock( Messages.get( WndContract.class, "none" ), 6 );
			none.maxWidth( W );
			none.hardlight( 0xAAAAAA );
			none.setPos( 0, y );
			add( none );
			y = none.bottom() + 3;
		}

		for (int i = this.page * PER_PAGE; i < Math.min( scrolls.size(), (this.page + 1) * PER_PAGE ); i++){
			final Item it = scrolls.get( i );
			final int have = it.quantity();
			int sel = picks.containsKey( it ) ? picks.get( it ) : 0;
			ColorBlock bg = new ColorBlock( W, ROW - 1, (i % 2 == 0) ? 0xFF2E2934 : 0xFF26222B );
			bg.x = 0; bg.y = y;
			add( bg );
			ItemSprite icon = new ItemSprite( it );
			icon.x = 1; icon.y = y + (ROW - 1 - icon.height()) / 2f;
			add( icon );
			RenderedTextBlock nm = PixelScene.renderTextBlock( Messages.titleCase( it.name() ), 6 );
			nm.maxWidth( W - 18 - 52 );
			nm.setPos( 18, y + (ROW - 1 - nm.height()) / 2f );
			if (sel > 0) nm.hardlight( 0xFFE070 );
			add( nm );
			//− 선택 / 가진 장수 +
			RedButton minus = new RedButton( "-", 7 ){
				@Override
				protected void onClick(){ change( it, -1 ); }
			};
			minus.setRect( W - 50, y + 1, 14, ROW - 3 );
			minus.enable( sel > 0 );
			add( minus );
			RenderedTextBlock cnt = PixelScene.renderTextBlock( sel + "/" + have, 6 );
			cnt.setPos( W - 36 + (22 - cnt.width()) / 2f, y + (ROW - 1 - cnt.height()) / 2f );
			add( cnt );
			RedButton plus = new RedButton( "+", 7 ){
				@Override
				protected void onClick(){ change( it, 1 ); }
				@Override
				protected boolean onLongClick(){ change( it, have ); return true; }
			};
			plus.setRect( W - 14, y + 1, 14, ROW - 3 );
			plus.enable( sel < have );
			add( plus );
			y += ROW;
		}

		if (pages > 1){
			final int pg = this.page;
			IconButton prev = new IconButton( Icons.LEFTARROW.get() ){
				@Override
				protected void onClick(){ reopen( pg - 1 ); }
			};
			prev.setRect( 0, y + 1, 20, 14 );
			prev.enable( pg > 0 );
			add( prev );
			IconButton next = new IconButton( Icons.RIGHTARROW.get() ){
				@Override
				protected void onClick(){ reopen( pg + 1 ); }
			};
			next.setRect( W - 20, y + 1, 20, 14 );
			next.enable( pg < pages - 1 );
			add( next );
			RenderedTextBlock pt = PixelScene.renderTextBlock( Messages.get( WndSummonBook.class, "page", pg + 1, pages ), 6 );
			pt.setPos( (W - pt.width()) / 2f, y + 4 );
			add( pt );
			y += 17;
		}

		int total = 0;
		for (int v : picks.values()) total += v;
		int made = (tome.contracts() + total) / ContractRing.PER_SCROLL;
		int rest = (tome.contracts() + total) % ContractRing.PER_SCROLL;
		RenderedTextBlock sum = PixelScene.renderTextBlock( Messages.get( WndContract.class, "sum", total, made, rest, ContractRing.PER_SCROLL ), 6 );
		sum.maxWidth( W );
		sum.setPos( 0, y + 2 );
		add( sum );
		y = sum.bottom() + 3;

		final int tot = total;
		RedButton all = new RedButton( Messages.get( WndContract.class, "pick_all" ), 7 ){
			@Override
			protected void onClick(){
				for (Item s : new ArrayList<>( WndContract.this.scrolls() )) WndContract.this.picks.put( s, s.quantity() );
				reopen( WndContract.this.page );
			}
		};
		all.setRect( 0, y, (W - 2) / 2f, 18 );
		add( all );
		RedButton ok = new RedButton( Messages.get( WndContract.class, "offer" ), 7 ){
			@Override
			protected void onClick(){
				hide();
				WndContract.this.tome.offer( Dungeon.hero, WndContract.this.picks );
			}
		};
		ok.setRect( all.right() + 2, y, (W - 2) / 2f, 18 );
		ok.enable( tot > 0 );
		ok.textColor( 0xFFE070 );
		add( ok );
		y = ok.bottom();

		resize( W, (int) y + 1 );
	}

	private ArrayList<Item> scrolls(){
		ArrayList<Item> out = new ArrayList<>();
		for (Item it : Dungeon.hero.belongings){
			if (it instanceof Scroll && it.quantity() > 0) out.add( it );
		}
		return out;
	}

	private void change( Item it, int d ){
		int cur = picks.containsKey( it ) ? picks.get( it ) : 0;
		cur = Math.max( 0, Math.min( it.quantity(), cur + d ) );
		if (cur == 0) picks.remove( it ); else picks.put( it, cur );
		reopen( page );
	}

	private void reopen( int pg ){
		hide();
		GameScene.show( new WndContract( tome, picks, pg ) );
	}
}
